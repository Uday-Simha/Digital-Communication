from enum import Enum,IntEnum as SourceIntEnum
from typing import Type

class _EnumBase:
    @classmethod
    def get_member_keys(cls: Type[Enum]) -> list[str]:
        return [name for name in cls.__members__.keys()]

    @classmethod
    def get_member_values(cls: Type[Enum]) -> list:
        return [item.value for item in cls.__members__.values()]
    
class IntEnum(_EnumBase, SourceIntEnum):
    """Integer Enum"""

    pass

class StrEnum(_EnumBase, str, Enum):
    """String Enum"""

    pass

class Organizationtype(StrEnum):
    """Organization Type"""

    Business = 'Business'
    Individual = 'Individual'

class industries(StrEnum):
    """Industries"""

    InformationTechnology = "InformationTechnology"
    HealthcareandPharmaceuticals = "HealthcareandPharmaceuticals"
    Manufacturing = "Manufacturing"
    ConstructionandInfrastructure = "ConstructionandInfrastructure"
    FinancialServices = "FinancialServices"
    RetailandECommerce = "RetailandE-Commerce"
    LogisticsandTransportation = "LogisticsandTransportation"
    Education = "Education"
    GovernmentandPublicSector = "GovernmentandPublicSector"
    HospitalityandTourism = "HospitalityandTourism"
    EnergyandUtilities = "EnergyandUtilities"
    ProfessionalServices = "ProfessionalServices"
    Others= "Others"
    NONE ="None"

class Organizationsize(StrEnum):
    """OrganizationSize"""
    OnetoTen = '1-10'
    ElevantoFifty = '11-50'
    FiftyonetoHundred = '51-100'
    OnenotOnetoTwoFifty = '101-250'
    TwofiftyOnetoFiveHundred = '251-500'
    FiveHundredPlus ='500+'
    NONE = 'None'

class LoginType(StrEnum):
    """Login Type"""

    System = 'System'
    User = 'User'
    



class ProviderConnectionSettingstype(StrEnum):
    """Provider Connection Settings Type"""
    BOOLEAN = "Boolean"
    NUMBER = "Number"
    DATE = "Date"
    SELECT = "Select"
    MULTI_SELECT = "Multi-Select"
    TEXT = "Text"

class TenantStatus(StrEnum):
    """TenantStatus"""
    Active ='Active'
    In_Active = 'In Active'
    On_Hold = 'On Hold'

class UserStatus(StrEnum):
    """Status"""

    Created = 'Created'
    SentInvitation = 'SentInvitation'
    ResentInvitation = 'ResentInvitation'
    Registered = 'Registered'
    PasswordReset = 'PasswordReset'

class TourStatus(StrEnum):
    """Tour Status"""

    Active = 'Active'
    Completed = 'Completed'
    Requested = 'Requested'

class MaritalStatus(StrEnum):
    """Marital Status"""

    Married = 'Married'
    Single = 'Single'
    Widowed = 'Widowed'
    Divorced = 'Divorced'
    Cohabiting = 'Cohabiting'
    RegisteredPartnership = 'RegisteredPartnership'
    Concubine = 'Concubine'
    Separated = 'Separated'

class Gender(StrEnum):
    """Gender"""

    Male = 'Male'
    Female = 'Female'
    NonSpecific = 'Non-Specific'

class EmploymentStatus(StrEnum):
    """Employment Status"""

    Active = 'Active'
    Inactive = 'Inactive'
    OnLongVacation = 'OnLongVacation'

class TokenPurpose(StrEnum):
    """TokenPurpose"""

    Registration ='Registration'
    PasswordReset ='PasswordReset'
    Login ='Login'
    Microsoft = 'Microsoft'
class Category(StrEnum):
    "Category"

    Partner = 'Partner'
    Customer = 'Customer'
    StayConnect = 'StayConnect'
    Others ='Others'

class Userrole(StrEnum):
    Admin='Admin'
    User='User'
    StayConnectAdmin='StayConnectAdmin'
    Others='Others'

class Roundingmethod(StrEnum):
    """Rounding Method"""

    Normal = 'Normal'
    Upward = 'Upward'
    Downward = 'Downward'

class Decimalplace(StrEnum):
    """Decimal Place"""

    Zero = '0'
    One = '1'
    Two = '2'
    Three = '3'
    Four = '4'
    Five = '5'
    Six = '6'



class SaasRoles(StrEnum):
    Super_Admin = 'Super Admin'
    Partner_Admin='Partner Admin'
    Customer_Admin='Customer Admin'
    User = 'User'


class TenantTypeSizes(StrEnum):
    """TenantTypeSize"""
    OnetoTen = '1-10'
    ElevantoFifty = '11-50'
    FiftyonetoHundred = '51-100'
    OnenotOnetoTwoFifty = '101-250'
    TwofiftyOnetoFiveHundred = '251-500'
    FiveHundredPlus ='500+'
    NONE = 'None'



class TenantType(StrEnum):
    """Tenant Type"""

    Business = 'Business'
    Individual = 'Individual'

class DefaultDateFormat(StrEnum):
    """Default Date Format"""

    mm_dd_yyyy = 'mm/dd/yyyy'
    dd_mm_yyyy = 'dd/mm/yyyy'
    yyyy_mm_dd = 'yyyy/mm/dd'
    mm_dd_yyyy_dash = 'mm-dd-yyyy'
    dd_mm_yyyy_dash = 'dd-mm-yyyy'
    yyyy_mm_dd_dash = 'yyyy-mm-dd'
    mm_dd_yyyy_dot = 'mm.dd.yyyy'
    dd_mm_yyyy_dot = 'dd.mm.yyyy'
    yyyy_mm_dd_dot = 'yyyy.mm.dd'
    MM_dd_yyyy = 'MM/dd/yyyy'
    dd_MM_yyyy = 'dd/MM/yyyy'
    YYYY_MM_DD = 'yyyy/MM/dd'
    MM_dd_yyyy_dash_alt = 'MM-dd-yyyy'
    dd_MM_yyyy_dash_alt = 'dd-MM-yyyy'
    YYYY_MM_DD_dash_alt = 'yyyy-MM-dd'
    MM_dd_yyyy_dot_alt = 'MM.dd.yyyy'
    dd_MM_yyyy_dot_alt = 'dd.MM.yyyy'
    YYYY_MM_DD_dot_alt = 'yyyy.MM.dd'

class AddressPurpose(StrEnum):
    """Address Purpose"""

    Permanent = 'Permanent'
    Contact = 'Contact'

class Reportsection(StrEnum):
    EARNING = "Earning"
    DEDUCTION = "Deduction"
    TOTAL_GROSS_EARNINGS = "Total Gross Earnings"
    TOTAL_DEDUCTIONS = "Total Deductions"
    TOTAL_NET_EARNINGS = "Total Net Earnings"

class paysliptype(StrEnum):
    Payslip = "Payslip"
    thirteenth_month = "13th Month Pay"
    Incentive = "Incentive"

class enitity(StrEnum):
   """enitity"""
   PayRollHeader= 'PayRollHeader'
   PayRollLine= 'PayRollLine'