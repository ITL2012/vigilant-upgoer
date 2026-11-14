// vigilant-upgoer - power board node.  Every definition that more than one file needs.
//
// The ribbon is the only link to the flight controller, and it is a SHARED bus: the same two
// conductors (ribbon pins 18/19) carry I3C1 on the STM32H7R3Z8T6, which are the SAME package pins
// as I2C1_SCL/I2C1_SDA on PB6/PB7.  That one fact shapes this whole file:
//
//   * discovery uses I3C  - Dynamic Address Assignment plus the target's PID/BCR/DCR, so the FC
//     learns WHAT is on the bus, not merely that something answered;
//   * the legacy I2C parts on the same wires (the MCP4725 at 0x60/0x61, the Wio-S3 which has no
//     I3C peripheral at all) stay as fixed-address I2C devices on a MIXED bus;
//   * in-application programming uses I2C, because the STM32 ROM bootloader speaks I2C and the
//     controller can simply drop out of I3C mode onto the same two wires -- no extra conductors,
//     and no programmer needed beyond the Tag-Connect pads for recovery.
//
// Nothing here assumes it is running on the real target: PROTOCOL_HOST_BUILD strips the HAL so the
// discovery and register logic can be unit-tested natively.

#pragma once

#include <stdint.h>
#include <stddef.h>

// ---------------------------------------------------------------------------------------------
// Build-time identity.  Reported by the identity registers so the FC can tell a flashed board from
// a stale one, and a wrong-slot board from a right one.
#ifndef NODE_BOARD_ID
#define NODE_BOARD_ID 0x10
#endif
#ifndef NODE_FW_MAJOR
#define NODE_FW_MAJOR 0
#endif
#ifndef NODE_FW_MINOR
#define NODE_FW_MINOR 1
#endif

namespace upgoer {

// ---------------------------------------------------------------------------------------------
// Board type codes.  These are the high nibble of every node's board id, so a single read tells the
// FC what kind of board it has found before it knows anything else.
enum BoardType : uint8_t {
    BOARD_TYPE_FLIGHT_CONTROLLER = 0x00,
    BOARD_TYPE_POWER            = 0x10,
    BOARD_TYPE_DAUGHTER_GPS_WIO = 0x20,
    BOARD_TYPE_PYRO             = 0x30,
    BOARD_TYPE_SPARE            = 0x70,
};

// ---------------------------------------------------------------------------------------------
// Bus addresses.  One lane, so every address must be unique and the allocations are recorded here
// rather than discovered by experiment.
//
//   0x50..0x57  board-identity EEPROMs (I2C only; NOT discoverable over I3C - a legacy part cannot
//               be given a dynamic address, which is exactly why I3C is used for discovery and
//               these are only a fallback for boards that cannot do I3C)
//   0x60/0x61   MCP4725 DAC, strapped by its A0 pin
//   0x68        reserved - GNSS receiver on the daughterboard
//   dynamic     this node, when running as an I3C target
enum BusAddr : uint8_t {
    ADDR_EEPROM_BASE = 0x50,
    ADDR_EEPROM_LAST = 0x57,
    ADDR_DAC_MCP4725 = 0x60,
    ADDR_GNSS        = 0x68,
    // Fallback static address, used only if the controller does not run Dynamic Address Assignment.
    ADDR_POWER_FALLBACK = 0x21,
};

// ---------------------------------------------------------------------------------------------
// Register map.  Read-only registers come first, then the writable ones, then the command window.
// A single byte address keeps a full status poll to one transaction, which matters because this
// shares a 100-400 kHz lane with the DAC.
enum Reg : uint8_t {
    REG_ID_BOARD_TYPE   = 0x00,   // r   high nibble = BoardType
    REG_ID_NODE         = 0x01,   // r   instance within the type
    REG_ID_FW_MAJOR     = 0x02,   // r
    REG_ID_FW_MINOR     = 0x03,   // r
    REG_ID_CAPS         = 0x04,   // r   bitfield, see Capability
    REG_STATUS          = 0x05,   // r   bitfield, see Status
    REG_FAULT           = 0x06,   // r   latched, cleared by CMD_CLEAR_FAULT
    REG_VBAT_MV_HI      = 0x07,   // r   pack voltage, millivolts, big-endian
    REG_VBAT_MV_LO      = 0x08,
    REG_RAIL_MV_HI      = 0x09,   // r   servo rail, millivolts (measured, not commanded)
    REG_RAIL_MV_LO      = 0x0A,
    REG_RAIL_MA_HI      = 0x0B,   // r   servo rail current, milliamps
    REG_RAIL_MA_LO      = 0x0C,
    REG_TEMP_C          = 0x0D,   // r   board temperature, signed degrees C
    REG_RAIL_SETPOINT   = 0x0E,   // rw  commanded servo rail, 100 mV per count, 40..60 -> 4.0..6.0 V
    REG_RAIL_ENABLE     = 0x0F,   // rw  0 = rail off (load switch open), 1 = on
    REG_BUZZER_MODE     = 0x10,   // rw  see BuzzerMode
    REG_BUZZER_FREQ_HZ  = 0x11,   // rw  packed: 0 = off, else 50 Hz per count
    REG_LED_OVERRIDE    = 0x12,   // rw  0 = firmware drives the LED from status, else RGB565-ish
    REG_LED_OVERRIDE_HI = 0x13,
    REG_CMD             = 0x20,   // w   see Command
    REG_SCRATCH         = 0x7F,   // rw  liveness test only
};

enum Capability : uint16_t {
    CAP_RAIL_CONTROL   = 1u << 0,
    CAP_RAIL_SENSE     = 1u << 1,
    CAP_CONTINUITY     = 1u << 2,   // pyro-style continuity sense present
    CAP_BUZZER         = 1u << 3,
    CAP_STATUS_LED     = 1u << 4,
    CAP_PROGRAMMABLE   = 1u << 5,   // accepts an in-application update over the bus
};

enum Status : uint8_t {
    ST_RAIL_ENABLED  = 1u << 0,
    ST_RAIL_IN_REG   = 1u << 1,     // measured rail within tolerance of the setpoint
    ST_OVERCURRENT   = 1u << 2,
    ST_OVERTEMP      = 1u << 3,
    ST_VBAT_LOW      = 1u << 4,
    ST_FAULT_LATCHED = 1u << 5,
    ST_STANDBY       = 1u << 6,     // commanded safe, awaiting a request
    ST_UPDATING      = 1u << 7,     // do not trust measurements while set
};

enum Fault : uint8_t {
    FLT_NONE             = 0x00,
    FLT_RAIL_OVERCURRENT = 0x01,
    FLT_RAIL_UNDERVOLT   = 0x02,
    FLT_VBAT_LOW         = 0x03,
    FLT_OVERTEMP         = 0x04,
    FLT_BAD_COMMAND      = 0x05,
    FLT_SENSOR_IMPLAUSIBLE = 0x06,
};

enum Command : uint8_t {
    CMD_NONE          = 0x00,
    CMD_CLEAR_FAULT   = 0x01,
    CMD_SAVE_DEFAULTS = 0x02,
    CMD_ENTER_BOOTLOADER = 0x03,    // jumps to the ROM bootloader; the FC then reprograms over I2C
    CMD_SELF_TEST     = 0x04,
};

enum BuzzerMode : uint8_t {
    BUZZ_OFF     = 0,
    BUZZ_CONT    = 1,
    BUZZ_BEEP    = 2,               // N beeps, count in REG_BUZZER_FREQ_HZ high nibble
    BUZZ_FAULT   = 3,               // the fault cadence; cannot be silenced while a fault is latched
};

// ---------------------------------------------------------------------------------------------
// Limits.  These are the ones that protect hardware, and they come from the board design rather
// than from taste:
//
//   * the servo rail is a TPS54560 non-synchronous buck, 5 A, 6.3 A minimum switch current limit;
//   * F1 is a 6 A polyfuse -- so the rail limit must stay below it, and three pyro channels firing
//     together at ~2 A each would be 6 A and trip it;
//   * the ribbon's FFC contacts are rated 0.5 A each, and four of them (pins 2-5) carry the whole
//     1093 mA logic stack.
enum Limits : uint32_t {
    RAIL_MIN_MV          = 4000,
    RAIL_MAX_MV          = 6000,
    RAIL_DEFAULT_MV      = 6000,
    RAIL_OC_TRIP_MA      = 5500,    // below the TPS54560's 6.3 A limit and below F1's 6 A
    RAIL_OC_CLEAR_MA     = 4000,
    VBAT_LOW_MV          = 6000,    // 2S pack: 3.0 V per cell
    VBAT_CRITICAL_MV     = 5800,
    TEMP_WARN_C          = 85,
    TEMP_TRIP_C          = 100,
    SENSE_ADC_FULL_MV    = 3300,
    SENSE_SHUNT_MOHM     = 5,       // rail current shunt
    SENSE_GAIN           = 50,      // current-sense amplifier gain
};

// ---------------------------------------------------------------------------------------------
// Pin map.  Named for what they do, not for the package, so a pinout change is one edit here.
// The rail-control DAC is deliberately NOT listed: the MCP4725 is the existing I2C device at
// 0x60, already placed and working, and the C5 has no verified DAC -- so the setpoint continues to
// go out over I2C while this node owns the sensing, the limits and the status.
struct Pins {
    // Ribbon interface (the two shared conductors)
    static constexpr int I3C_SDA = 0;      // PB7 shared with I2C1_SDA
    static constexpr int I3C_SCL = 1;      // PB6 shared with I2C1_SCL
    static constexpr int BOOT0   = 2;      // pulled low; the FC drives it high to enter the ROM BL
    static constexpr int NRST    = 3;
    // Board functions
    static constexpr int RAIL_EN      = 4; // load-switch enable
    static constexpr int RAIL_CURRENT = 5; // ADC: current-sense amplifier output
    static constexpr int RAIL_VOLTAGE = 6; // ADC: rail divider
    static constexpr int VBAT_SENSE   = 7; // ADC: pack divider
    static constexpr int BUZZER_PWM   = 8; // timer output -> buzzer driver
    static constexpr int LED_R        = 9;
    static constexpr int LED_G        = 10;
    static constexpr int LED_B        = 11;
    static constexpr int SWDIO        = 12;
    static constexpr int SWCLK        = 13;
};

// ---------------------------------------------------------------------------------------------
// Timing.  Every period is justified by what it protects, because a wrong number here is a rail
// that either trips on inrush or does not trip during a stall.
enum Timing : uint32_t {
    POLL_MS            = 10,     // control/sense loop
    TELEM_MS           = 50,     // status sampling into the registers
    OC_TRIP_MS         = 5,      // overcurrent must persist this long to trip: longer than a servo
                                 // inrush, far shorter than a stalled servo taking 2.5 A
    OC_RETRY_MS        = 500,
    OC_RETRY_LIMIT     = 3,      // consecutive trips before the rail latches off
    BUZZ_BEEP_MS       = 120,
    UPDATE_LOCKOUT_MS  = 2000,   // no updates while the rail is enabled
    I3C_CLOCK_HZ       = 12500000,
    I2C_FALLBACK_HZ    = 400000,
};

// ---------------------------------------------------------------------------------------------
// LED policy.  One common-anode RGB 0603, three GPIOs, so the colour is a status code and needs no
// host involvement to be useful during bring-up.
enum LedColour : uint8_t {
    LED_OFF, LED_RED, LED_GREEN, LED_BLUE, LED_AMBER, LED_WHITE,
};

struct LedState {
    LedColour colour;
    bool      blink;
};

// ---------------------------------------------------------------------------------------------
// Shared state.  One struct so the control loop, the bus service and the LED task all see the same
// numbers, and so a host build can drive it with no HAL at all.
struct Measurements {
    uint16_t vbat_mv;
    uint16_t rail_mv;
    uint16_t rail_ma;
    int8_t   temp_c;
    bool     valid;
};

struct NodeState {
    Measurements meas;
    uint16_t     setpoint_mv;
    bool         rail_enabled;
    uint8_t      status;
    uint8_t      fault;
    uint8_t      buzz_mode;      // BuzzerMode; its OWN field, deliberately not packed into status
    uint8_t      led_override;   // 0 = the firmware's policy drives the LED from status
    uint8_t      oc_trip_count;
    uint32_t     last_oc_ms;
    uint16_t     caps;
    uint32_t     uptime_ms;
};

extern NodeState g_state;

// ---------------------------------------------------------------------------------------------
// Interface between the modules.  Declared here so main.cpp stays a wiring diagram.
void     sense_poll(uint32_t now_ms);
bool     rail_set(uint16_t mv);
void     rail_enable(bool on);
void     protection_step(uint32_t now_ms);
uint8_t  reg_read(uint8_t reg, uint8_t *out, uint8_t len);
uint8_t  reg_write(uint8_t reg, const uint8_t *in, uint8_t len);
void     cmd_execute(uint8_t cmd);
void     buzzer_step(uint32_t now_ms);
void     led_apply(LedState s);
LedState led_policy(void);

}  // namespace upgoer
