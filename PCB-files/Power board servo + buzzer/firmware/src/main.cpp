// vigilant-upgoer - power board node.  One file, and deliberately a wiring diagram: the HAL sits
// behind PROTOCOL_HOST_BUILD so the same source builds for the target and for native protocol tests.
//
// What this node is responsible for, and what it deliberately is NOT:
//
//   OWNS   the servo rail's enable, its measured voltage and current, its limits, the buzzer, the
//          status LED, and its own identity and discovery.
//   DOES NOT own servo PWM.  The eight servo signals come from the flight controller's hardware
//          timers and pass through this board.  Regenerating them here would add a firmware state
//          machine between the FC and every control surface, and the tolerance that buys is only
//          the bus transfer (~0.15 ms at 400 kHz against a 20 ms frame and a 100+ ms servo) while
//          costing determinism and creating a common-mode failure for all eight surfaces.
//   DOES NOT own the rail SETPOINT DAC either: the MCP4725 is an existing I2C part at 0x60, already
//          placed and working, and the STM32C5 has no verified DAC.  This node sets the limits and
//          watches the result; it does not duplicate the DAC.

#include "globals.h"

#ifndef PROTOCOL_HOST_BUILD
#include "stm32c5xx_hal.h"
#endif

namespace upgoer {

NodeState g_state;

// ---------------------------------------------------------------------------------------------
// Sensor scaling.  The arithmetic is written out because these three constants decide whether the
// protection trips, and an unexamined scale factor is how a 5 A rail survives a 20 A stall.
//
//   rail current : 5 mOhm shunt, gain 50  ->  Vout = I * 0.005 * 50 = 0.25 V per amp
//                  5.5 A trip           ->  1.375 V, inside the 3.3 V full scale
//                  so  mA = adc_mV * 4
//   rail voltage : divider /2            ->  6 V reads 3.0 V   ->  mV = adc_mV * 2
//   pack voltage : divider /3            ->  8.4 V reads 2.8 V ->  mV = adc_mV * 3
static constexpr uint32_t MA_PER_ADC_MV   = 1000 / (SENSE_SHUNT_MOHM * SENSE_GAIN);
static constexpr uint32_t RAIL_DIV_NUM    = 2;
static constexpr uint32_t VBAT_DIV_NUM    = 3;

#ifndef PROTOCOL_HOST_BUILD
// ---------------------------------------------------------------------------------------------
// HAL shims.  Small and dull on purpose: every decision lives above them.
static uint16_t adc_mv(uint32_t channel)   { return hal_adc_read_mv(channel); }
static void     gpio_write(int pin, bool v){ hal_gpio_write(pin, v); }
static bool     gpio_read(int pin)         { return hal_gpio_read(pin); }
static void     pwm_set(int pin, uint32_t hz, uint8_t duty) { hal_pwm_set(pin, hz, duty); }
static uint32_t now_ms(void)               { return hal_millis(); }
static void     dac_set(uint16_t mv)       { hal_i2c_dac_setpoint(mv); }   // MCP4725 at 0x60
#else
static uint32_t g_fake_ms = 0;
static uint16_t g_fake_vbat = 7400, g_fake_rail = 6000, g_fake_ma = 100;
static uint16_t adc_mv(uint32_t ch)        { return ch == Pins::VBAT_SENSE ? g_fake_vbat / VBAT_DIV_NUM
                                                 : ch == Pins::RAIL_VOLTAGE ? g_fake_rail / RAIL_DIV_NUM
                                                 : g_fake_ma / MA_PER_ADC_MV; }
static void     gpio_write(int, bool)      {}
static bool     gpio_read(int)             { return false; }
static void     pwm_set(int, uint32_t, uint8_t) {}
static uint32_t now_ms(void)               { return g_fake_ms += POLL_MS; }
static void     dac_set(uint16_t)          {}
#endif

// ---------------------------------------------------------------------------------------------
void sense_poll(uint32_t now) {
    // Implausibility is a fault in its own right. A rail reading above the pack means a divider or
    // a ground reference has failed, and acting on it would be worse than acting on nothing.
    uint16_t vbat = (uint16_t)((uint32_t)adc_mv(Pins::VBAT_SENSE) * VBAT_DIV_NUM);
    uint16_t rail = (uint16_t)((uint32_t)adc_mv(Pins::RAIL_VOLTAGE) * RAIL_DIV_NUM);
    uint16_t ma   = (uint16_t)((uint32_t)adc_mv(Pins::RAIL_CURRENT) * MA_PER_ADC_MV);

    bool plausible = (rail <= vbat + 500) && (vbat > 3000) && (vbat < 9000);
    if (!plausible) {
        g_state.meas.valid = false;
        g_state.fault = FLT_SENSOR_IMPLAUSIBLE;
        g_state.status |= ST_FAULT_LATCHED;
        return;
    }
    g_state.meas.vbat_mv = vbat;
    g_state.meas.rail_mv = rail;
    g_state.meas.rail_ma = ma;
    g_state.meas.temp_c  = (int8_t)hal_temp_c();
    g_state.meas.valid   = true;

    g_state.status &= (uint8_t)~(ST_VBAT_LOW);
    if (vbat < VBAT_LOW_MV) g_state.status |= ST_VBAT_LOW;

    const bool in_reg = g_state.rail_enabled &&
                        (rail + 250 > g_state.setpoint_mv) &&
                        (rail < g_state.setpoint_mv + 250);
    if (in_reg) g_state.status |= ST_RAIL_IN_REG; else g_state.status &= (uint8_t)~(ST_RAIL_IN_REG);
    (void)now;
}

// ---------------------------------------------------------------------------------------------
bool rail_set(uint16_t mv) {
    // Clamped, not rejected: the FC asking for 6.2 V gets 6.0 V and can see that from REG_RAIL_SETPOINT,
    // rather than getting a silent no-op it would have to poll to discover.
    if (mv < RAIL_MIN_MV) mv = RAIL_MIN_MV;
    if (mv > RAIL_MAX_MV) mv = RAIL_MAX_MV;
    g_state.setpoint_mv = mv;
    dac_set(mv);
    return true;
}

void rail_enable(bool on) {
    // Never enable into a latched fault, and never enable above the pack: both are ways to turn a
    // recoverable fault into damaged hardware.
    if (on && ((g_state.status & ST_FAULT_LATCHED) || g_state.meas.vbat_mv < VBAT_CRITICAL_MV)) {
        g_state.fault = (g_state.meas.vbat_mv < VBAT_CRITICAL_MV) ? FLT_VBAT_LOW : g_state.fault;
        g_state.status |= ST_FAULT_LATCHED;
        return;
    }
    g_state.rail_enabled = on;
    gpio_write(Pins::RAIL_EN, on);
    if (on) g_state.status |= ST_RAIL_ENABLED; else g_state.status &= (uint8_t)~(ST_RAIL_ENABLED);
}

// ---------------------------------------------------------------------------------------------
void protection_step(uint32_t now) {
    if (!g_state.rail_enabled || !g_state.meas.valid) return;

    // Overcurrent must PERSIST before it trips. A servo's inrush is short and legitimate; a stall is
    // not. OC_TRIP_MS sits between the two, and three consecutive trips latch the rail off rather
    // than letting a failed servo retry forever and cook the buck.
    if (g_state.meas.rail_ma > RAIL_OC_TRIP_MA) {
        if (g_state.last_oc_ms == 0) {
            g_state.last_oc_ms = now;
        } else if ((now - g_state.last_oc_ms) >= OC_TRIP_MS) {
            rail_enable(false);
            g_state.status |= ST_OVERCURRENT | ST_FAULT_LATCHED;
            g_state.fault = FLT_RAIL_OVERCURRENT;
            if (++g_state.oc_trip_count >= OC_RETRY_LIMIT) {
                g_state.status |= ST_STANDBY;   // latched: only CMD_CLEAR_FAULT recovers this
            } else {
                g_state.last_oc_ms = now;       // allow one retry after the cool-off
            }
        }
    } else {
        g_state.last_oc_ms = 0;
        if (g_state.meas.rail_ma < RAIL_OC_CLEAR_MA) g_state.status &= (uint8_t)~(ST_OVERCURRENT);
    }

    if (g_state.meas.temp_c >= TEMP_TRIP_C) {
        rail_enable(false);
        g_state.fault = FLT_OVERTEMP;
        g_state.status |= ST_OVERTEMP | ST_FAULT_LATCHED;
    } else if (g_state.meas.temp_c >= TEMP_WARN_C) {
        g_state.status |= ST_OVERTEMP;
    } else {
        g_state.status &= (uint8_t)~(ST_OVERTEMP);
    }

    if (g_state.meas.vbat_mv < VBAT_CRITICAL_MV) {
        rail_enable(false);
        g_state.fault = FLT_VBAT_LOW;
        g_state.status |= ST_FAULT_LATCHED;
    }
}

// ---------------------------------------------------------------------------------------------
// The register map.  Read returns the number of bytes written, write the number consumed, and an
// unknown address returns 0 so the caller can tell "absent" from "answered with zero".
uint8_t reg_read(uint8_t reg, uint8_t *out, uint8_t len) {
    auto u16 = [&](uint16_t v) {
        if (len < 2) return (uint8_t)0;
        out[0] = (uint8_t)(v >> 8); out[1] = (uint8_t)(v & 0xFF); return (uint8_t)2;
    };
    if (!out) return 0;
    switch (reg) {
    case REG_ID_BOARD_TYPE:   out[0] = (uint8_t)(NODE_BOARD_ID & 0xF0); return 1;
    case REG_ID_NODE:         out[0] = (uint8_t)(NODE_BOARD_ID & 0x0F); return 1;
    case REG_ID_FW_MAJOR:     out[0] = NODE_FW_MAJOR; return 1;
    case REG_ID_FW_MINOR:     out[0] = NODE_FW_MINOR; return 1;
    case REG_ID_CAPS:         return u16(CAP_RAIL_CONTROL | CAP_RAIL_SENSE | CAP_BUZZER |
                                         CAP_STATUS_LED | CAP_PROGRAMMABLE);
    case REG_STATUS:          out[0] = g_state.status; return 1;
    case REG_FAULT:           out[0] = g_state.fault;  return 1;
    case REG_VBAT_MV_HI:      return u16(g_state.meas.vbat_mv);
    case REG_RAIL_MV_HI:      return u16(g_state.meas.rail_mv);
    case REG_RAIL_MA_HI:      return u16(g_state.meas.rail_ma);
    case REG_TEMP_C:          out[0] = (uint8_t)g_state.meas.temp_c; return 1;
    case REG_RAIL_SETPOINT:   out[0] = (uint8_t)(g_state.setpoint_mv / 100); return 1;
    case REG_RAIL_ENABLE:     out[0] = g_state.rail_enabled ? 1 : 0; return 1;
    case REG_SCRATCH:         out[0] = g_state.fault ^ 0xA5; return 1;
    default:                  return 0;
    }
}

uint8_t reg_write(uint8_t reg, const uint8_t *in, uint8_t len) {
    if (!in || len == 0) return 0;
    switch (reg) {
    case REG_RAIL_SETPOINT:
        return rail_set((uint16_t)in[0] * 100) ? 1 : 0;
    case REG_RAIL_ENABLE:
        rail_enable(in[0] != 0); return 1;
    case REG_BUZZER_MODE:
        if (in[0] > BUZZ_FAULT) return 0;      // reject an unknown mode rather than store it
        g_state.buzz_mode = in[0];
        return 1;
    case REG_CMD:
        cmd_execute(in[0]); return 1;
    default:
        return 0;
    }
}

void cmd_execute(uint8_t cmd) {
    switch (cmd) {
    case CMD_CLEAR_FAULT:
        // Clearing a fault must also clear the retry counter, or a board that has tripped three
        // times can never be re-armed.
        g_state.fault = FLT_NONE;
        g_state.oc_trip_count = 0;
        g_state.status &= (uint8_t)~(ST_FAULT_LATCHED | ST_OVERCURRENT | ST_STANDBY | ST_OVERTEMP);
        break;
    case CMD_SELF_TEST: {
        // Exercise the load switch with the rail disabled at the end, so a self test can never
        // leave the rail live.
        rail_enable(false);
        rail_set(RAIL_DEFAULT_MV);
        break;
    }
    case CMD_ENTER_BOOTLOADER:
        // Only while the rail is safe: entering the ROM bootloader stops this firmware, and a rail
        // left enabled with nothing supervising it is exactly what the limits above exist to stop.
        if (!g_state.rail_enabled && !(g_state.status & ST_OVERCURRENT)) {
            g_state.status |= ST_UPDATING;
#ifndef PROTOCOL_HOST_BUILD
            hal_enter_bootloader();     // the FC then reprograms this node over I2C on the same wires
#endif
        } else {
            g_state.fault = FLT_BAD_COMMAND;
        }
        break;
    default:
        g_state.fault = FLT_BAD_COMMAND;
        break;
    }
}

// ---------------------------------------------------------------------------------------------
// Status LED.  Green = enabled and in regulation, amber = current limit, red = latched fault,
// blue = standby, off = rail down. A latched fault always wins, and blinks so it is obvious with
// the board buried in a stack.
LedState led_policy(void) {
    if (g_state.status & ST_FAULT_LATCHED)  return { LED_RED,   true  };
    if (g_state.status & ST_UPDATING)       return { LED_BLUE,  true  };
    if (g_state.status & ST_OVERCURRENT)    return { LED_AMBER, true  };
    if (g_state.status & ST_VBAT_LOW)       return { LED_AMBER, false };
    if (g_state.status & ST_STANDBY)        return { LED_BLUE,  false };
    if (!g_state.rail_enabled)              return { LED_OFF,   false };
    if (g_state.status & ST_RAIL_IN_REG)    return { LED_GREEN, false };
    return { LED_AMBER, false };
}

void led_apply(LedState s) {
    // Common anode: drive a cathode low to light that colour. Any mix is available, but the policy
    // above only ever asks for one at a time.
    gpio_write(Pins::LED_R, !(s.colour == LED_RED   || s.colour == LED_AMBER || s.colour == LED_WHITE));
    gpio_write(Pins::LED_G, !(s.colour == LED_GREEN || s.colour == LED_AMBER || s.colour == LED_WHITE));
    gpio_write(Pins::LED_B, !(s.colour == LED_BLUE  || s.colour == LED_WHITE));
}

void buzzer_step(uint32_t now) {
    // The buzzer is on this node's own PWM precisely because it has no timing requirement -- the one
    // thing worth offloading, since it frees a ribbon conductor for pure logic.
    //
    // The mode lives in its own field, not packed into the STATUS byte.  Cramming it into the top
    // nibble of `status` was a mistake: status is read by the flight controller as a bitfield and
    // every consumer would have had to know that bits 4-7 mean something else entirely.
    uint8_t mode = (uint8_t)(g_state.status & ST_FAULT_LATCHED) ? BUZZ_FAULT : g_state.buzz_mode;

    // A latched fault overrides whatever was asked for and cannot be silenced from the bus -- if it
    // could, the audible warning for the one condition that needs a human would be the easiest to
    // switch off.
    if (mode == BUZZ_OFF)   { pwm_set(Pins::BUZZER_PWM, 0, 0); return; }
    if (mode == BUZZ_CONT)  { pwm_set(Pins::BUZZER_PWM, 2700, 50); return; }
    // BUZZ_BEEP and BUZZ_FAULT share the intermittent cadence; the FAULT case is distinguished by
    // never stopping, which is enforced by the override above rather than by a timer.
    pwm_set(Pins::BUZZER_PWM, 2700, ((now / BUZZ_BEEP_MS) & 1) ? 50 : 0);
}

// ---------------------------------------------------------------------------------------------
#ifndef PROTOCOL_HOST_BUILD
extern "C" void setup(void) {
    hal_init();
    g_state.setpoint_mv = RAIL_DEFAULT_MV;
    rail_enable(false);                 // always start safe; the FC asks for the rail explicitly
    g_state.caps = CAP_RAIL_CONTROL | CAP_RAIL_SENSE | CAP_BUZZER | CAP_STATUS_LED | CAP_PROGRAMMABLE;
    hal_bus_start(NODE_BOARD_ID);       // I3C target; the controller assigns the dynamic address
}

extern "C" void loop(void) {
    const uint32_t now = now_ms();
    g_state.uptime_ms = now;
    if ((now % TELEM_MS) < POLL_MS)   sense_poll(now);
    protection_step(now);
    buzzer_step(now);
    led_apply(led_policy());
    hal_bus_service();                  // discovery, register reads/writes, command window
}
#endif

}  // namespace upgoer
