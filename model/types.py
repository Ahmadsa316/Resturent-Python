from enum import Enum, auto

class EventType(Enum):
    REG_CUSTOMER = auto()
    DRIVE_THRU_CUSTOMER = auto()
    CASHIER = auto()
    KIOSK = auto()
    DRIVE_THRU = auto()
    FOOD_PREP = auto()
    DRIVE_THRU_PREP = auto()
    PICK_UP = auto()
    DRIVE_THRU_PICK_UP = auto()
    DEP = auto()

class ServiceType(Enum):
    CASHIER = "CASHIER"
    KIOSK = "KIOSK"
    DRIVE_THRU = "DRIVE_THRU"
