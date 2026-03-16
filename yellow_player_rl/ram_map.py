"""RAM address constants and reader helpers for Pokemon Yellow."""

# --- RAM Addresses (Pokemon Yellow / Red-Blue era) ---
# These may need adjustment; use scripts/verify_ram.py to confirm.

ADDR_MAP_ID = 0xD35E
ADDR_PLAYER_Y = 0xD361
ADDR_PLAYER_X = 0xD362

ADDR_PARTY_COUNT = 0xD163

# Party pokemon data starts here, each slot is 0x2C (44) bytes apart
ADDR_PARTY_BASE = 0xD16B
PARTY_SLOT_SIZE = 0x2C

# Offsets within each party slot
OFFSET_HP_HI = 0x01  # Current HP high byte
OFFSET_HP_LO = 0x02  # Current HP low byte
OFFSET_LEVEL = 0x21  # Level
OFFSET_MAX_HP_HI = 0x22  # Max HP high byte
OFFSET_MAX_HP_LO = 0x23  # Max HP low byte

ADDR_BADGES = 0xD356

# Money: 3 bytes BCD
ADDR_MONEY = 0xD347  # 0xD347, 0xD348, 0xD349

# Pokedex owned bitfield: 19 bytes (152 pokemon, 1 bit each)
ADDR_POKEDEX_OWNED = 0xD2F7
POKEDEX_OWNED_LEN = 19

# Event flags
ADDR_EVENT_FLAGS = 0xD747
EVENT_FLAGS_LEN = 320


def read_byte(pyboy, addr: int) -> int:
    return pyboy.memory[addr]


def read_word_be(pyboy, addr: int) -> int:
    """Read a 2-byte big-endian value."""
    return (pyboy.memory[addr] << 8) | pyboy.memory[addr + 1]


def read_position(pyboy) -> tuple[int, int, int]:
    """Return (map_id, y, x)."""
    return (
        read_byte(pyboy, ADDR_MAP_ID),
        read_byte(pyboy, ADDR_PLAYER_Y),
        read_byte(pyboy, ADDR_PLAYER_X),
    )


def read_party_count(pyboy) -> int:
    return read_byte(pyboy, ADDR_PARTY_COUNT)


def read_party_hp(pyboy) -> list[tuple[int, int]]:
    """Return list of (current_hp, max_hp) for each party member."""
    count = read_party_count(pyboy)
    result = []
    for i in range(min(count, 6)):
        base = ADDR_PARTY_BASE + i * PARTY_SLOT_SIZE
        hp = read_word_be(pyboy, base + OFFSET_HP_HI)
        max_hp = read_word_be(pyboy, base + OFFSET_MAX_HP_HI)
        result.append((hp, max_hp))
    return result


def read_party_levels(pyboy) -> list[int]:
    """Return list of levels for each party member."""
    count = read_party_count(pyboy)
    result = []
    for i in range(min(count, 6)):
        base = ADDR_PARTY_BASE + i * PARTY_SLOT_SIZE
        result.append(read_byte(pyboy, base + OFFSET_LEVEL))
    return result


def read_badges(pyboy) -> int:
    """Return badge count (popcount of badge bitfield)."""
    return bin(read_byte(pyboy, ADDR_BADGES)).count("1")


def read_badges_raw(pyboy) -> int:
    """Return raw badge bitfield."""
    return read_byte(pyboy, ADDR_BADGES)


def read_money_bcd(pyboy) -> int:
    """Read 3-byte BCD money value."""
    money = 0
    for i in range(3):
        byte = read_byte(pyboy, ADDR_MONEY + i)
        money = money * 100 + (byte >> 4) * 10 + (byte & 0x0F)
    return money


def read_pokedex_count(pyboy) -> int:
    """Count number of pokemon owned in pokedex."""
    count = 0
    for i in range(POKEDEX_OWNED_LEN):
        count += bin(read_byte(pyboy, ADDR_POKEDEX_OWNED + i)).count("1")
    return count


def read_pokedex_raw(pyboy) -> list[int]:
    """Return raw pokedex owned bytes."""
    return [read_byte(pyboy, ADDR_POKEDEX_OWNED + i) for i in range(POKEDEX_OWNED_LEN)]


def read_event_flags(pyboy) -> bytes:
    """Return event flags as bytes."""
    return bytes(read_byte(pyboy, ADDR_EVENT_FLAGS + i) for i in range(EVENT_FLAGS_LEN))


def read_event_flag_count(pyboy) -> int:
    """Count number of event flags set."""
    count = 0
    for i in range(EVENT_FLAGS_LEN):
        count += bin(read_byte(pyboy, ADDR_EVENT_FLAGS + i)).count("1")
    return count
