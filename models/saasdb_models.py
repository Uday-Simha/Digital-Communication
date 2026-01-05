from typing import List, Optional

from sqlalchemy import Boolean, Column, DateTime, Double, Enum, ForeignKeyConstraint, Index, Integer, LargeBinary, PrimaryKeyConstraint, Sequence, String, Table, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship
from sqlalchemy.orm.base import Mapped

Base = declarative_base()
metadata = Base.metadata


class Contacts(Base):
    __tablename__ = 'Contacts'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Contacts_pk'),
        UniqueConstraint('ContactId', name='Contacts_ContactId_key')
    )

    Firstname = mapped_column(String(250), nullable=False)
    Lastname = mapped_column(String(250), nullable=False)
    Email = mapped_column(String(120), nullable=False)
    Phonenumber = mapped_column(String(20), nullable=False)
    Tags = mapped_column(Text, nullable=False)
    Status = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    PhoneVerificationStatus = mapped_column(Boolean, server_default=text('false'))
    EmailVerificationStatus = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ContactId = mapped_column(String(20))
    ContactGroupId = mapped_column(String(30))
    BusinessCard = mapped_column(LargeBinary)


class RateLimitLogs(Base):
    __tablename__ = 'RateLimitLogs'
    __table_args__ = (
        PrimaryKeyConstraint('LogId', name='RateLimitLogs_pk'),
    )

    LogId = mapped_column(String(20), server_default=text("('LI-'::text || (nextval('ratelimitlogs_id_seq'::regclass))::text)"))
    UserId = mapped_column(String(60))
    OrganizationId = mapped_column(Integer)
    APIRoute = mapped_column(Text)
    RecId = mapped_column(Integer)
    DateTime_ = mapped_column('DateTime', DateTime)
    SubOrganizationId = mapped_column(Integer)


class RateLimitSettings(Base):
    __tablename__ = 'RateLimitSettings'
    __table_args__ = (
        PrimaryKeyConstraint('SettingId', name='RateLimitSettings_pk'),
    )

    SettingId = mapped_column(String(20), server_default=text("('RS-'::text || (nextval('ratelimitsettings_id_seq'::regclass))::text)"))
    LimitType = mapped_column(Enum('User', 'Organization', name='limittype'), nullable=False)
    OrgId = mapped_column(Integer, nullable=False)
    UserId = mapped_column(String(120))
    EndpointId = mapped_column(String(300))
    Limit = mapped_column(Integer)
    Period = mapped_column(Integer)
    SubOrganizationId = mapped_column(Integer)


class RetrySettings(Base):
    __tablename__ = 'RetrySettings'
    __table_args__ = (
        PrimaryKeyConstraint('SettingId', name='RetrySettings_pk'),
    )

    SettingId = mapped_column(String(20))
    MaxRetries = mapped_column(Integer)
    ErrorCode = mapped_column(Integer)
    Delay = mapped_column(Integer)
    MaxDelay = mapped_column(Integer)


class STPApiConfiguration(Base):
    __tablename__ = 'STPApiConfiguration'
    __table_args__ = (
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='api01'),
        PrimaryKeyConstraint('RecId', name='STPApis_pkey')
    )

    RecId = mapped_column(Integer, Sequence('STPApis_RecId_seq'))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    Endpoint = mapped_column(Text)
    LocationId = mapped_column(String(20))
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ProductId = mapped_column(String(20))

    STPLocation: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPApiConfiguration_')
    STPTenant: Mapped[List['STPTenant']] = relationship('STPTenant', uselist=True, back_populates='STPApiConfiguration_')
    STPEnvironmentConfig: Mapped[List['STPEnvironmentConfig']] = relationship('STPEnvironmentConfig', uselist=True, back_populates='STPApiConfiguration_')
    STPOrganizationEnvironmentConfig: Mapped[List['STPOrganizationEnvironmentConfig']] = relationship('STPOrganizationEnvironmentConfig', uselist=True, back_populates='STPApiConfiguration_')
    STPTrialTenants: Mapped[List['STPTrialTenants']] = relationship('STPTrialTenants', uselist=True, back_populates='STPApiConfiguration_')


class STPAutomations(Base):
    __tablename__ = 'STPAutomations'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='automotions_pk'),
    )

    Name = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Workflow = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))


class STPCountries(Base):
    __tablename__ = 'STPCountries'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPCountries_pk'),
        UniqueConstraint('CountryCode', name='STPCountries_CountryCode_key'),
        UniqueConstraint('CountryId', name='STPCountries_CountryId_key'),
        UniqueConstraint('CountryName', name='STPCountries_CountryName_key')
    )

    CountryId = mapped_column(String(30), nullable=False)
    CountryName = mapped_column(String(60), nullable=False)
    CountryCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    DateFormat = mapped_column(Enum('mm/dd/yyyy', 'dd/mm/yyyy', 'yyyy/mm/dd', 'mm-dd-yyyy', 'dd-mm-yyyy', 'yyyy-mm-dd', 'mm.dd.yyyy', 'dd.mm.yyyy', 'yyyy.mm.dd', 'MM/dd/yyyy', 'dd/MM/yyyy', 'yyyy/MM/dd', 'MM-dd-yyyy', 'dd-MM-yyyy', 'yyyy-MM-dd', 'MM.dd.yyyy', 'dd.MM.yyyy', 'yyyy.MM.dd', name='defaultdateformat'), nullable=False)
    FiscalYear = mapped_column(Enum('JAN-DEC', 'FEB-JAN', 'MAR-FEB', 'APR-MAR', 'MAY-APR', 'JUN-MAY', 'JUL-JUN', 'AUG-JUL', 'SEP-AUG', 'OCT-SEP', 'NOV-OCT', 'DEC-NOV', name='globalfiscalyearid'), nullable=False)
    Code = mapped_column(String(20), nullable=False)
    DefaultLanguageId = mapped_column(String(20))
    DefaultCurrencyId = mapped_column(String(30))
    DefaultTimezoneId = mapped_column(Text)
    Capital = mapped_column(String(30))
    Region = mapped_column(String(50))
    FlagUrl = mapped_column(String(250))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    DefaultMileage = mapped_column(Enum('KM', 'Miles', name='mileageunit'))
    TimezoneValue = mapped_column(String(30))

    STPStates: Mapped[List['STPStates']] = relationship('STPStates', uselist=True, back_populates='STPCountries_')
    TAXTaxGroups: Mapped[List['TAXTaxGroups']] = relationship('TAXTaxGroups', uselist=True, back_populates='STPCountries_')
    TAXTaxGroupsGlobal: Mapped[List['TAXTaxGroupsGlobal']] = relationship('TAXTaxGroupsGlobal', uselist=True, back_populates='STPCountries_')
    TAXTaxCodes: Mapped[List['TAXTaxCodes']] = relationship('TAXTaxCodes', uselist=True, back_populates='STPCountries_')


class STPDataBaseTable(Base):
    __tablename__ = 'STPDataBaseTable'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPDataBaseTable_pkey'),
        UniqueConstraint('DataBaseId', name='STPDataBaseTable_DataBaseId_unique')
    )

    DatabaseServer = mapped_column(String(500), nullable=False)
    RecId = mapped_column(Integer)
    DataBaseId = mapped_column(String(20), server_default=text("('DATA-'::text || lpad((nextval('data_id_seq'::regclass))::text, 3, '0'::text))"))
    DatabaseName = mapped_column(String(250))
    UserName = mapped_column(String(250))
    Password = mapped_column(String(250))
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    Port = mapped_column(Integer)
    DatabaseType = mapped_column(String(250))
    ProductId = mapped_column(String(120))
    Description = mapped_column(Text)

    STPOrganizationEnvironmentConfig: Mapped[List['STPOrganizationEnvironmentConfig']] = relationship('STPOrganizationEnvironmentConfig', uselist=True, back_populates='STPDataBaseTable_')
    STPTrialTenants: Mapped[List['STPTrialTenants']] = relationship('STPTrialTenants', uselist=True, back_populates='STPDataBaseTable_')


class STPEmailQueue(Base):
    __tablename__ = 'STPEmailQueue'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='SYSEmailQueue_pk'),
    )

    NotificationType = mapped_column(Enum('Reminder', 'Notification', 'Onboarding', 'System', name='emailnotificationtype'), nullable=False)
    ToEmail = mapped_column(String(255), nullable=False)
    FromEmail = mapped_column(String(255), nullable=False)
    Content = mapped_column(Text, nullable=False)
    Subject = mapped_column(String(255), nullable=False)
    Status = mapped_column(Enum('Sent', 'Delivered', 'Opened', 'Clicked', 'Soft Bounce', 'Hard Bounce', 'Invalid Email', 'Deferred', 'Complaint', 'Unsubscribed', 'Blocked', 'Error', 'In Queue', name='emailstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    MessageId = mapped_column(String(50))
    FailureReason = mapped_column(String(255))
    CC = mapped_column(String(255))
    BCC = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)


class STPGeography(Base):
    __tablename__ = 'STPGeography'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPGeography_pkey'),
    )

    Name = mapped_column(String(100), nullable=False)
    RecId = mapped_column(Integer)
    Type = mapped_column(Enum('Continent', 'Country', 'State', 'City', 'Region', 'Other', name='type'), nullable=False)
    GeographyID = mapped_column(String(20), server_default=text("('GEO-'::text || lpad((nextval('geo_id_seq'::regclass))::text, 3, '0'::text))"))
    Code = mapped_column(String(10))
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))


class STPGlobalCurrencies(Base):
    __tablename__ = 'STPGlobalCurrencies'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPCurrencyGlobal_pk'),
        UniqueConstraint('CurrencyCode', name='STPGlobalCurrencies_CurrencyCode_key'),
        UniqueConstraint('GlobalCurrencyId', name='STPGlobalCurrencies_GlobalCurrencyId_key')
    )

    GlobalCurrencyId = mapped_column(String(100), nullable=False)
    CurrencyCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    GlobalCurrencyName = mapped_column(String(80))
    CurrencySymbol = mapped_column(String(10))
    CurrencyFormat = mapped_column(String(30))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPPartnerLegalAndBankDetails: Mapped[List['STPPartnerLegalAndBankDetails']] = relationship('STPPartnerLegalAndBankDetails', uselist=True, back_populates='STPGlobalCurrencies_')
    STPPayments: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, back_populates='STPGlobalCurrencies_')


class STPLocation(Base):
    __tablename__ = 'STPLocation'
    __table_args__ = (
        ForeignKeyConstraint(['ParentLocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='STPLocation_fk_parent'),
        ForeignKeyConstraint(['ProductId', 'CreatedBy'], ['STPUsers.ProductId', 'STPUsers.UserId'], onupdate='CASCADE', name='STPLocation_fk_createdby'),
        ForeignKeyConstraint(['ProductId', 'ModifiedBy'], ['STPUsers.ProductId', 'STPUsers.UserId'], onupdate='CASCADE', name='STPLocation_fk_modifiedby'),
        PrimaryKeyConstraint('RecId', name='STPLocation_pkey'),
        UniqueConstraint('LocationId', name='STPLocation_LocationId_key')
    )

    RecId = mapped_column(Integer)
    LocationType = mapped_column(Enum('Country', 'Region', name='locationtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    LocationId = mapped_column(String(20), server_default=text("('Loc-'::text || lpad((nextval('loc_id_seq'::regclass))::text, 3, '0'::text))"))
    LocationName = mapped_column(String(60))
    Description = mapped_column(Text)
    ParentLocationId = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ProductId = mapped_column(String(20))

    STPApiConfiguration_: Mapped[List['STPApiConfiguration']] = relationship('STPApiConfiguration', uselist=True, back_populates='STPLocation')
    # STPLocation: Mapped[Optional['STPLocation']] = relationship('STPLocation', remote_side=[RecId], back_populates='STPLocation_reverse')
    # STPLocation_reverse: Mapped[List['STPLocation']] = relationship('STPLocation', uselist=True, remote_side=[ParentLocationId], back_populates='STPLocation')
    STPUsers: Mapped[Optional['STPUsers']] = relationship('STPUsers', foreign_keys=[ProductId, CreatedBy], back_populates='STPLocation_')
    STPUsers_: Mapped[Optional['STPUsers']] = relationship('STPUsers', foreign_keys=[ProductId, ModifiedBy], back_populates='STPLocation1')
    STPTenant: Mapped[List['STPTenant']] = relationship('STPTenant', uselist=True, back_populates='STPLocation_')
    STPUIConfiguration: Mapped[List['STPUIConfiguration']] = relationship('STPUIConfiguration', uselist=True, back_populates='STPLocation_')
    STPEnvironmentConfig: Mapped[List['STPEnvironmentConfig']] = relationship('STPEnvironmentConfig', uselist=True, back_populates='STPLocation_')
    STPOrganizationEnvironmentConfig: Mapped[List['STPOrganizationEnvironmentConfig']] = relationship('STPOrganizationEnvironmentConfig', uselist=True, back_populates='STPLocation_')
    STPTrialTenants: Mapped[List['STPTrialTenants']] = relationship('STPTrialTenants', uselist=True, back_populates='STPLocation_')


class STPMetrics(Base):
    __tablename__ = 'STPMetrics'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPMetrics_pkey'),
        UniqueConstraint('MetricsId', name='unique_metricsid')
    )

    MetricName = mapped_column(String(50), nullable=False)
    AggregationType = mapped_column(Enum('Count', 'Countunique', 'Latest', 'Max', 'Sum', name='aggregationtype'), nullable=False)
    RecId = mapped_column(Integer)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    MetricsId = mapped_column(String(30), server_default=text("('METRICS-'::text || (nextval('metrics_id_seq'::regclass))::text)"))
    Description = mapped_column(Text)
    FieldName = mapped_column(String(50))
    Recurring = mapped_column(Boolean)
    Price = mapped_column(Double(53))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ProductName = mapped_column(String(50))
    Limit = mapped_column(Double(53))
    ProductId = mapped_column(String(120))

    STPMetricAddOn: Mapped[List['STPMetricAddOn']] = relationship('STPMetricAddOn', uselist=True, back_populates='STPMetrics_')
    STPSubscriptionPlans: Mapped[List['STPSubscriptionPlans']] = relationship('STPSubscriptionPlans', uselist=True, back_populates='STPMetrics_')


class STPNotificationTypes(Base):
    __tablename__ = 'STPNotificationTypes'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPNotificationTypes_pk'),
        UniqueConstraint('NotificationTypeId', name='STPNotificationTypes_NotificationTypeId_key')
    )

    NotificationTypeId = mapped_column(String(20), nullable=False)
    Area = mapped_column(Enum('TenantNotification', 'SubscriptionNotification', 'PartnerNotification', 'CustomerNotification', name='notificationtemplatearea'), nullable=False)
    RecId = mapped_column(Integer)
    Event = mapped_column(String(160))
    Description = mapped_column(String(300))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPNotificationPreferences: Mapped[List['STPNotificationPreferences']] = relationship('STPNotificationPreferences', uselist=True, back_populates='STPNotificationTypes_')


class STPPartner(Base):
    __tablename__ = 'STPPartner'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Partner_pk'),
        UniqueConstraint('PartnerId', name='unique_partnerid'),
        UniqueConstraint('PrimaryContactEmailAddress', name='unique_partner_id')
    )

    PartnerId = mapped_column(String(120), nullable=False, server_default=text("('PART-'::text || (nextval('partner_id_seq'::regclass))::text)"))
    EntityType = mapped_column(Enum('Person', 'Organization', name='entitytype'), nullable=False)
    BusinessType = mapped_column(Enum('Pvt Ltd', 'LLP', 'Partnership', 'Sole Proprietor', name='businesstype'), nullable=False)
    PartnerStatus = mapped_column(Enum('Registered', 'Approved', 'Cancelled', 'On-hold', 'Draft', 'Created', name='partnerstatus'), nullable=False)
    PrimaryContactEmailAddress = mapped_column(String(120), nullable=False)
    PrimaryContactMobileNumber = mapped_column(String(20), nullable=False)
    TypeofPartnership = mapped_column(Text, nullable=False)
    RecId = mapped_column(Integer)
    PrimaryContactLastName = mapped_column(String(50), nullable=False)
    PrimaryContactFirstName = mapped_column(String(50), nullable=False)
    CompanyName = mapped_column(Text)
    CompanyRegistrationNumber = mapped_column(Text)
    DateofIncorporation = mapped_column(DateTime)
    TaxIdentificationNumber = mapped_column(Text)
    NationalId = mapped_column(Text)
    WebsiteURL = mapped_column(Text)
    PrimaryContactDesignation = mapped_column(String(100))
    AlternateMobileNumber = mapped_column(String(20))
    PrimaryContactLinkedInProfileURL = mapped_column(Text)
    SupportContactName = mapped_column(String(100))
    SupportEmailAddress = mapped_column(String(120))
    TechnicalContactName = mapped_column(Text)
    TechnicalContactEmail = mapped_column(String(120))
    BillingEmailAddress = mapped_column(String(120))
    BillingContactName = mapped_column(String(120))
    RegisteredCountry = mapped_column(String(30))
    RegisteredState = mapped_column(String(30))
    RegisteredCity = mapped_column(String(100))
    RegisteredZipCode = mapped_column(String(30))
    OperationalAddress = mapped_column(Text)
    BillingAddress = mapped_column(Text)
    NumberofEmployees = mapped_column(Enum('1-10', '11-50', '51-100', '101-250', '251-500', '500+', 'None', name='numberofemployees'))
    BriefCompanyProfile = mapped_column(Text)
    YearsinBusiness = mapped_column(Integer)
    ExperienceinSaaSImplementations = mapped_column(Text)
    OtherinSaaSImplementations = mapped_column(Text)
    Certifications = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    PrimaryContactMiddleName = mapped_column(String(50))

    STPUsers: Mapped[List['STPUsers']] = relationship('STPUsers', uselist=True, back_populates='STPPartner_')
    STPActivityLogs: Mapped[List['STPActivityLogs']] = relationship('STPActivityLogs', uselist=True, back_populates='STPPartner_')
    STPPartnerCommisionEarnings: Mapped[List['STPPartnerCommisionEarnings']] = relationship('STPPartnerCommisionEarnings', uselist=True, back_populates='STPPartner_')
    STPPartnerCommissions: Mapped[List['STPPartnerCommissions']] = relationship('STPPartnerCommissions', uselist=True, foreign_keys='[STPPartnerCommissions.PartnerId]', back_populates='STPPartner_')
    STPPartnerCommissions_: Mapped[List['STPPartnerCommissions']] = relationship('STPPartnerCommissions', uselist=True, foreign_keys='[STPPartnerCommissions.PartnerId]', back_populates='STPPartner1')
    STPPartnerDeclarations: Mapped[List['STPPartnerDeclarations']] = relationship('STPPartnerDeclarations', uselist=True, back_populates='STPPartner_')
    STPPartnerLegalAndBankDetails: Mapped[List['STPPartnerLegalAndBankDetails']] = relationship('STPPartnerLegalAndBankDetails', uselist=True, back_populates='STPPartner_')
    STPPartnerMarketing: Mapped[List['STPPartnerMarketing']] = relationship('STPPartnerMarketing', uselist=True, back_populates='STPPartner_')
    STPPartnerPayouts: Mapped[List['STPPartnerPayouts']] = relationship('STPPartnerPayouts', uselist=True, back_populates='STPPartner_')
    STPPartnerTechnicalCapabilities: Mapped[List['STPPartnerTechnicalCapabilities']] = relationship('STPPartnerTechnicalCapabilities', uselist=True, back_populates='STPPartner_')
    STPPartnershipDetails: Mapped[List['STPPartnershipDetails']] = relationship('STPPartnershipDetails', uselist=True, back_populates='STPPartner_')
    STPTenantProductMapping: Mapped[List['STPTenantProductMapping']] = relationship('STPTenantProductMapping', uselist=True, back_populates='STPPartner_')
    STPTenantSubscriptions: Mapped[List['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', uselist=True, back_populates='STPPartner_')
    STPPayments: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, back_populates='STPPartner_')


class STPPartnershipTypes(Base):
    __tablename__ = 'STPPartnershipTypes'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPPartnershipTypes_pkey'),
    )

    Name = mapped_column(String(100), nullable=False)
    RecId = mapped_column(Integer)
    PartnershipTypeID = mapped_column(String(50))
    Description = mapped_column(Text)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))


class STPProduct(Base):
    __tablename__ = 'STPProduct'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPProduct_pk'),
        UniqueConstraint('ProductId', name='unique_product_id'),
        Index('STPProduct_ProductName_Category_idx', 'ProductName', 'ProductCategory', unique=True)
    )

    ProductName = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    ProductId = mapped_column(String(20))
    ProductCategory = mapped_column(Enum('Saas Application', 'Service', name='productcategory'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ReDirectUrl = mapped_column(Text)

    EndpointEntityMappings: Mapped[List['EndpointEntityMappings']] = relationship('EndpointEntityMappings', uselist=True, back_populates='STPProduct_')
    STPPartnerCommissions: Mapped[List['STPPartnerCommissions']] = relationship('STPPartnerCommissions', uselist=True, back_populates='STPProduct_')
    STPTenantProductMapping: Mapped[List['STPTenantProductMapping']] = relationship('STPTenantProductMapping', uselist=True, back_populates='STPProduct_')
    STPSubscriptionPlans: Mapped[List['STPSubscriptionPlans']] = relationship('STPSubscriptionPlans', uselist=True, back_populates='STPProduct_')
    STPDiscounts: Mapped[List['STPDiscounts']] = relationship('STPDiscounts', uselist=True, back_populates='STPProduct_')
    STPTenantSubscriptions: Mapped[List['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', uselist=True, back_populates='STPProduct_')
    STPPayments: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, back_populates='STPProduct_')


t_STPSubscriptionModules = Table(
    'STPSubscriptionModules', metadata,
    Column('ModuleId', String(20), server_default=text("('MOD-'::text || (nextval('module_id_seq'::regclass))::text)")),
    Column('ModuleName', String(25), nullable=False),
    Column('CreatedBy', String(120), nullable=False),
    Column('CreatedDatetime', DateTime),
    Column('ModifiedBy', String(120), nullable=False),
    Column('ModifiedDatetime', DateTime),
    Column('RecId', Integer),
    UniqueConstraint('ModuleName', name='STPSubscriptionModules_ModuleName_key'),
    UniqueConstraint('RecId', name='STPSubscriptionModules_RecId_key')
)


class STPTenant(Base):
    __tablename__ = 'STPTenant'
    __table_args__ = (
        ForeignKeyConstraint(['ApiId'], ['STPApiConfiguration.RecId'], onupdate='CASCADE', name='tenant02'),
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='tenant01'),
        ForeignKeyConstraint(['UiId'], ['STPUIConfiguration.RecId'], onupdate='CASCADE', name='tenant03'),
        PrimaryKeyConstraint('RecId', name='STPTenants'),
        UniqueConstraint('Domain', name='unique_tenant_domain'),
        UniqueConstraint('EmailId', name='unique_tenant_emailid'),
        UniqueConstraint('TenantId', name='unique_tenant_id')
    )

    TenantId = mapped_column(Integer, nullable=False)
    TenantType = mapped_column(Enum('Business', 'Individual', name='tenanttype'), nullable=False)
    Category = mapped_column(Enum('Partner', 'Customer', 'StayConnect', 'Others', name='category'), nullable=False)
    EmailId = mapped_column(String(180), nullable=False)
    PrimaryContactNumber = mapped_column(String(20), nullable=False)
    ContactFirstName = mapped_column(String(50), nullable=False)
    ContactLastName = mapped_column(String(50), nullable=False)
    CountryCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    Industries = mapped_column(Enum('InformationTechnology', 'HealthcareandPharmaceuticals', 'Manufacturing', 'ConstructionandInfrastructure', 'FinancialServices', 'RetailandE-Commerce', 'LogisticsandTransportation', 'Education', 'GovernmentandPublicSector', 'HospitalityandTourism', 'EnergyandUtilities', 'ProfessionalServices', 'Others', 'None', name='industries'), nullable=False)
    TenantName = mapped_column(String(120))
    AddressLine = mapped_column(String(300))
    State = mapped_column(String(30))
    Website = mapped_column(String(180))
    ContactMiddleName = mapped_column(String(50))
    TenantTypeSize = mapped_column(Enum('1-10', '11-50', '51-100', '101-250', '251-500', '500+', 'None', name='tenanttypesize'))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    DefaultCurrency = mapped_column(String(30))
    Domain = mapped_column(String(120))
    TenantStatus = mapped_column(Enum('Active', 'In Active', 'On Hold', name='tenantstatus'))
    PrimaryContactDesignation = mapped_column(String(60))
    OtherIndustry = mapped_column(Text)
    ApiId = mapped_column(Integer)
    UiId = mapped_column(Integer)
    LocationId = mapped_column(String(20))
    CurrencyList = mapped_column(Text)
    ProductId = mapped_column(String(20))
    DataBaseId = mapped_column(String(20))

    STPApiConfiguration_: Mapped[Optional['STPApiConfiguration']] = relationship('STPApiConfiguration', back_populates='STPTenant')
    STPLocation_: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPTenant')
    STPUIConfiguration: Mapped[Optional['STPUIConfiguration']] = relationship('STPUIConfiguration', back_populates='STPTenant_')
    STPUsers: Mapped[List['STPUsers']] = relationship('STPUsers', uselist=True, back_populates='STPTenant_')
    STPActivityLogs: Mapped[List['STPActivityLogs']] = relationship('STPActivityLogs', uselist=True, back_populates='STPTenant_')
    STPEmailTemplate: Mapped[List['STPEmailTemplate']] = relationship('STPEmailTemplate', uselist=True, back_populates='STPTenant_')
    STPOrganizationAPIKeys: Mapped[List['STPOrganizationAPIKeys']] = relationship('STPOrganizationAPIKeys', uselist=True, back_populates='STPTenant_')
    STPOrganizationEnvironmentConfig: Mapped[List['STPOrganizationEnvironmentConfig']] = relationship('STPOrganizationEnvironmentConfig', uselist=True, back_populates='STPTenant_')
    STPPartnerCommisionEarnings: Mapped[List['STPPartnerCommisionEarnings']] = relationship('STPPartnerCommisionEarnings', uselist=True, back_populates='STPTenant_')
    STPPartnerCommissions: Mapped[List['STPPartnerCommissions']] = relationship('STPPartnerCommissions', uselist=True, back_populates='STPTenant_')
    STPTenantProductMapping: Mapped[List['STPTenantProductMapping']] = relationship('STPTenantProductMapping', uselist=True, foreign_keys='[STPTenantProductMapping.Customer]', back_populates='STPTenant_')
    STPTenantProductMapping_: Mapped[List['STPTenantProductMapping']] = relationship('STPTenantProductMapping', uselist=True, foreign_keys='[STPTenantProductMapping.TenantId]', back_populates='STPTenant1')
    STPTenantProductMapping1: Mapped[List['STPTenantProductMapping']] = relationship('STPTenantProductMapping', uselist=True, foreign_keys='[STPTenantProductMapping.TenantId]', back_populates='STPTenant2')
    STPUserProfilePics: Mapped[List['STPUserProfilePics']] = relationship('STPUserProfilePics', uselist=True, back_populates='STPTenant_')
    TAXTaxGroups: Mapped[List['TAXTaxGroups']] = relationship('TAXTaxGroups', uselist=True, back_populates='STPTenant_')
    TAXTaxCodes: Mapped[List['TAXTaxCodes']] = relationship('TAXTaxCodes', uselist=True, back_populates='STPTenant_')
    STPDiscounts: Mapped[List['STPDiscounts']] = relationship('STPDiscounts', uselist=True, back_populates='STPTenant_')
    STPTenantSubscriptions: Mapped[List['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', uselist=True, foreign_keys='[STPTenantSubscriptions.Customer]', back_populates='STPTenant_')
    STPTenantSubscriptions_: Mapped[List['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', uselist=True, foreign_keys='[STPTenantSubscriptions.TenantId]', back_populates='STPTenant1')
    TAXTaxCodeMappings: Mapped[List['TAXTaxCodeMappings']] = relationship('TAXTaxCodeMappings', uselist=True, back_populates='STPTenant_')
    TAXTaxValues: Mapped[List['TAXTaxValues']] = relationship('TAXTaxValues', uselist=True, back_populates='STPTenant_')
    STPPayments: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, foreign_keys='[STPPayments.Customer]', back_populates='STPTenant_')
    STPPayments_: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, foreign_keys='[STPPayments.TenantId]', back_populates='STPTenant1')


class STPTimezones(Base):
    __tablename__ = 'STPTimezones'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPTimezones_pk'),
        UniqueConstraint('TimezoneId', name='STPTimezones_TimezoneId_key')
    )

    TimezoneId = mapped_column(String(90), nullable=False)
    RecId = mapped_column(Integer)
    TimezoneName = mapped_column(String(90))
    TimezoneCode = mapped_column(String(120))
    IsActive = mapped_column(Boolean, server_default=text('true'))


class STPUIConfiguration(Base):
    __tablename__ = 'STPUIConfiguration'
    __table_args__ = (
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='ui01'),
        PrimaryKeyConstraint('RecId', name='STPUis_pkey')
    )

    RecId = mapped_column(Integer, Sequence('STPUis_RecId_seq'))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    Endpoint = mapped_column(Text)
    LocationId = mapped_column(String(20))
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ProductId = mapped_column(String(20))

    STPTenant_: Mapped[List['STPTenant']] = relationship('STPTenant', uselist=True, back_populates='STPUIConfiguration')
    STPLocation_: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPUIConfiguration')
    STPEnvironmentConfig: Mapped[List['STPEnvironmentConfig']] = relationship('STPEnvironmentConfig', uselist=True, back_populates='STPUIConfiguration_')
    STPOrganizationEnvironmentConfig: Mapped[List['STPOrganizationEnvironmentConfig']] = relationship('STPOrganizationEnvironmentConfig', uselist=True, back_populates='STPUIConfiguration_')
    STPTrialTenants: Mapped[List['STPTrialTenants']] = relationship('STPTrialTenants', uselist=True, back_populates='STPUIConfiguration_')


class STPUsers(Base):
    __tablename__ = 'STPUsers'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='Users_fk1'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='Users_fk0'),
        PrimaryKeyConstraint('RecId', name='SYSUsers'),
        Index('idx_stpusers_partnerid', 'PartnerId'),
        Index('idx_stpusers_tenantid', 'TenantId'),
        Index('user_Product_email', 'ProductId', 'UserId', unique=True)
    )

    UserId = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    UserName = mapped_column(String(130), nullable=False)
    PasswordHash = mapped_column(String(60), nullable=False)
    Email = mapped_column(String(300), nullable=False)
    UserStatus = mapped_column(Enum('Created', 'SentInvitation', 'ResentInvitation', 'Registered', 'PasswordReset', name='userstatus'), nullable=False)
    TourStatus = mapped_column(Enum('Active', 'Completed', 'Requested', name='tourstatus'), nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsSuperAdmin = mapped_column(Boolean, server_default=text('true'))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    EmailsForRecieptForwarding = mapped_column(Text)
    PartnerId = mapped_column(String(120))
    SaasRole = mapped_column(Enum('Super Admin', 'Partner Admin', 'Customer Admin', 'User', name='saasrole'))
    AllowLogin = mapped_column(Boolean, server_default=text('false'))
    ProductId = mapped_column(String(120))

    STPLocation_: Mapped[List['STPLocation']] = relationship('STPLocation', uselist=True, foreign_keys='[STPLocation.ProductId, STPLocation.CreatedBy]', back_populates='STPUsers')
    STPLocation1: Mapped[List['STPLocation']] = relationship('STPLocation', uselist=True, foreign_keys='[STPLocation.ProductId, STPLocation.ModifiedBy]', back_populates='STPUsers_')
    STPPartner_: Mapped[Optional['STPPartner']] = relationship('STPPartner', back_populates='STPUsers')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPUsers')
    STPActivityLogs: Mapped[List['STPActivityLogs']] = relationship('STPActivityLogs', uselist=True, foreign_keys='[STPActivityLogs.CreatedBy, STPActivityLogs.ProductId]', back_populates='STPUsers_')
    STPActivityLogs_: Mapped[List['STPActivityLogs']] = relationship('STPActivityLogs', uselist=True, foreign_keys='[STPActivityLogs.ModifiedBy, STPActivityLogs.ProductId]', back_populates='STPUsers1')
    STPActivityLogs1: Mapped[List['STPActivityLogs']] = relationship('STPActivityLogs', uselist=True, foreign_keys='[STPActivityLogs.UserId, STPActivityLogs.ProductId]', back_populates='STPUsers2')


class Post(Base):
    __tablename__ = 'post'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='post_pkey'),
    )

    title = mapped_column(String(30), nullable=False)
    text_ = mapped_column('text', String(63206), nullable=False)
    id = mapped_column(Integer)
    created_by_user_id = mapped_column(Integer, nullable=False)
    created_at = mapped_column(DateTime, nullable=False)
    is_deleted = mapped_column(Boolean, nullable=False)
    media_url = mapped_column(String)
    updated_at = mapped_column(DateTime)
    deleted_at = mapped_column(DateTime)


class Tier(Base):
    __tablename__ = 'tier'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='tier_pkey'),
    )

    name = mapped_column(String, nullable=False)
    id = mapped_column(Integer)
    created_at = mapped_column(DateTime, nullable=False)
    updated_at = mapped_column(DateTime)

    ratelimit: Mapped[List['Ratelimit']] = relationship('Ratelimit', uselist=True, back_populates='tier')


class Todo(Base):
    __tablename__ = 'todo'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='todo_pkey'),
    )

    title = mapped_column(String, nullable=False)
    is_done = mapped_column(Boolean, nullable=False)
    id = mapped_column(Integer)
    created_at = mapped_column(DateTime, nullable=False)
    description = mapped_column(String)


class Tokenblacklist(Base):
    __tablename__ = 'tokenblacklist'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='tokenblacklist_pkey'),
        Index('ix_tokenblacklist_token', 'token', unique=True)
    )

    id = mapped_column(Integer)
    token = mapped_column(String, nullable=False)
    expires_at = mapped_column(DateTime, nullable=False)


class User(Base):
    __tablename__ = 'user'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='user_pkey'),
    )

    RecId = mapped_column(Integer)
    UserId = mapped_column(String(120), nullable=False)
    FirstName = mapped_column(String(250), nullable=False)
    LastName = mapped_column(String(250), nullable=False)
    PasswordHash = mapped_column(String(250), nullable=False)
    Email = mapped_column(String(120), nullable=False)
    UserStatus = mapped_column(String, nullable=False)
    TourStatus = mapped_column(String, nullable=False)
    Country = mapped_column(String(30), nullable=False)
    IsSuperAdmin = mapped_column(Boolean, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    IsActive = mapped_column(Boolean, nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    State = mapped_column(String(90))
    City = mapped_column(String(90))
    SessionId = mapped_column(String(100))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    SetUpWidgets = mapped_column(Boolean)


class EndpointEntityMappings(Base):
    __tablename__ = 'EndpointEntityMappings'
    __table_args__ = (
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], onupdate='CASCADE', name='FK_Product'),
        PrimaryKeyConstraint('Id', name='EndpointEntityMappings_pk'),
        Index('EndpointEntityMappings_Area_index', 'APIPath', 'FunctionalEntityId', unique=True)
    )

    Id = mapped_column(String(20), server_default=text("('EM-'::text || (nextval('endpointentitymappings'::regclass))::text)"))
    APIPath = mapped_column(String(250))
    FunctionalEntityId = mapped_column(String(50))
    Description = mapped_column(String(220))
    ProductId = mapped_column(String(250))

    STPProduct_: Mapped[Optional['STPProduct']] = relationship('STPProduct', back_populates='EndpointEntityMappings')


class STPActivityLogs(Base):
    __tablename__ = 'STPActivityLogs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'ProductId'], ['STPUsers.UserId', 'STPUsers.ProductId'], name='STPActivityLogs_CreatedBy_fk'),
        ForeignKeyConstraint(['ModifiedBy', 'ProductId'], ['STPUsers.UserId', 'STPUsers.ProductId'], name='STPActivityLogs_ModifiedBy_fk'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='ActivityLogs-2'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='STPActivityLogs_tenant_fk'),
        ForeignKeyConstraint(['UserId', 'ProductId'], ['STPUsers.UserId', 'STPUsers.ProductId'], name='STPActivityLogs_UserId_fk'),
        PrimaryKeyConstraint('RecId', name='STPActivityLogs_pkey')
    )

    Email = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    LoginType = mapped_column(Enum('System', 'User', 'AuditLog', name='logintype'), nullable=False)
    TokenPurpose = mapped_column(Enum('Registration', 'PasswordReset', 'Login', 'None', 'Microsoft', name='tokenpurpose'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    ActivityID = mapped_column(String(20), server_default=text("('AUD-'::text || lpad((nextval('audit_id_seq'::regclass))::text, 3, '0'::text))"))
    UserId = mapped_column(String(120))
    LoginDateTime = mapped_column(DateTime)
    IPAddress = mapped_column(String(500))
    TokenExpiryDateTime = mapped_column(DateTime)
    AuditAction = mapped_column(Enum('INSERT', 'UPDATE', 'DELETE', name='action'))
    TableName = mapped_column(String(255))
    RecordID = mapped_column(String(50))
    ChangeTimestamp = mapped_column(DateTime)
    ChangedFields = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    PartnerId = mapped_column(String(120))
    JWTToken = mapped_column(Text)
    RefreshToken = mapped_column(Text)
    RefreshTokenExpiryDateTime = mapped_column(DateTime)
    EnableAndDisable = mapped_column(Boolean, server_default=text('true'))
    ProductId = mapped_column(String(120))

    STPUsers_: Mapped[Optional['STPUsers']] = relationship('STPUsers', foreign_keys=[CreatedBy, ProductId], back_populates='STPActivityLogs')
    STPUsers1: Mapped[Optional['STPUsers']] = relationship('STPUsers', foreign_keys=[ModifiedBy, ProductId], back_populates='STPActivityLogs_')
    STPPartner_: Mapped[Optional['STPPartner']] = relationship('STPPartner', back_populates='STPActivityLogs')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPActivityLogs')
    STPUsers2: Mapped[Optional['STPUsers']] = relationship('STPUsers', foreign_keys=[UserId, ProductId], back_populates='STPActivityLogs1')


class STPEmailTemplate(Base):
    __tablename__ = 'STPEmailTemplate'
    __table_args__ = (
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='STPEmailTemplateValidations_fk2'),
        PrimaryKeyConstraint('RecId', name='STPEmailTemplateValidations_pk'),
        UniqueConstraint('TemplateId', name='unique_template_id')
    )

    TemplateId = mapped_column(String(30), nullable=False)
    TemplateName = mapped_column(String(225), nullable=False)
    Area = mapped_column(Enum('TenantNotification', 'SubscriptionNotification', 'PartnerNotification', 'CustomerNotification', name='notificationtemplatearea'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Subject = mapped_column(String(255))
    Body = mapped_column(LargeBinary)
    BCC = mapped_column(Text)
    CC = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPEmailTemplate')
    STPNotificationPreferences: Mapped[List['STPNotificationPreferences']] = relationship('STPNotificationPreferences', uselist=True, back_populates='STPEmailTemplate_')


class STPEnvironmentConfig(Base):
    __tablename__ = 'STPEnvironmentConfig'
    __table_args__ = (
        ForeignKeyConstraint(['ApiId'], ['STPApiConfiguration.RecId'], onupdate='CASCADE', name='EnvironmentConfig02'),
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='EnvironmentConfig01'),
        ForeignKeyConstraint(['UiId'], ['STPUIConfiguration.RecId'], onupdate='CASCADE', name='EnvironmentConfig03'),
        PrimaryKeyConstraint('RecId', name='STPEnvironmentConfig_pkey')
    )

    RecId = mapped_column(Integer)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    LocationId = mapped_column(String(20))
    DatabaseId = mapped_column(String(20))
    ApiId = mapped_column(Integer)
    UiId = mapped_column(Integer)
    IsDefault = mapped_column(Boolean, server_default=text('false'))
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ProductId = mapped_column(String(20))

    STPApiConfiguration_: Mapped[Optional['STPApiConfiguration']] = relationship('STPApiConfiguration', back_populates='STPEnvironmentConfig')
    STPLocation_: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPEnvironmentConfig')
    STPUIConfiguration_: Mapped[Optional['STPUIConfiguration']] = relationship('STPUIConfiguration', back_populates='STPEnvironmentConfig')


class STPMetricAddOn(Base):
    __tablename__ = 'STPMetricAddOn'
    __table_args__ = (
        ForeignKeyConstraint(['MetricsId'], ['STPMetrics.MetricsId'], onupdate='CASCADE', name='MetricAddOns_fk0'),
        PrimaryKeyConstraint('RecId', name='MetricAddOns_pk')
    )

    MetricsId = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    MinValue = mapped_column(Double(53))
    MaxValue = mapped_column(Double(53))
    Price = mapped_column(Double(53))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPMetrics_: Mapped['STPMetrics'] = relationship('STPMetrics', back_populates='STPMetricAddOn')


class STPOrganizationAPIKeys(Base):
    __tablename__ = 'STPOrganizationAPIKeys'
    __table_args__ = (
        ForeignKeyConstraint(['OrganizationId'], ['STPTenant.TenantId'], ondelete='CASCADE', onupdate='CASCADE', name='FK_OrganizationId'),
        PrimaryKeyConstraint('RecId', name='OrgApiKeys_pk'),
        UniqueConstraint('ApiKey', name='Unique_Api_key')
    )

    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    ApiKey = mapped_column(String, nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    EffectiveTo = mapped_column(DateTime, nullable=False, server_default=text("'2154-12-31 23:59:00'::timestamp without time zone"))
    SubOrganizationId = mapped_column(Integer, nullable=False)
    UserId = mapped_column(String, nullable=False)
    DefaultDecimalSeperato = mapped_column(String(20), nullable=False)
    EmployeeId = mapped_column(String(20), nullable=False)
    Description = mapped_column(String(100))
    DefaultLanguageId = mapped_column(String(20))

    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPOrganizationAPIKeys')


class STPOrganizationEnvironmentConfig(Base):
    __tablename__ = 'STPOrganizationEnvironmentConfig'
    __table_args__ = (
        ForeignKeyConstraint(['ApiId'], ['STPApiConfiguration.RecId'], onupdate='CASCADE', name='EnvironmentConfig02'),
        ForeignKeyConstraint(['DataBaseId'], ['STPDataBaseTable.DataBaseId'], onupdate='CASCADE', name='EnvironmentConfig06'),
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='EnvironmentConfig01'),
        ForeignKeyConstraint(['OrganizationId'], ['STPTenant.TenantId'], onupdate='CASCADE', name='EnvironmentConfig07'),
        ForeignKeyConstraint(['UiId'], ['STPUIConfiguration.RecId'], onupdate='CASCADE', name='EnvironmentConfig03'),
        PrimaryKeyConstraint('RecId', name='STPOrganizationEnvironmentConfig_pkey')
    )

    RecId = mapped_column(Integer)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    ProductId = mapped_column(String(20))
    LocationId = mapped_column(String(20))
    ApiId = mapped_column(Integer)
    UiId = mapped_column(Integer)
    DataBaseId = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    OrganizationId = mapped_column(Integer)

    STPApiConfiguration_: Mapped[Optional['STPApiConfiguration']] = relationship('STPApiConfiguration', back_populates='STPOrganizationEnvironmentConfig')
    STPDataBaseTable_: Mapped[Optional['STPDataBaseTable']] = relationship('STPDataBaseTable', back_populates='STPOrganizationEnvironmentConfig')
    STPLocation_: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPOrganizationEnvironmentConfig')
    STPTenant_: Mapped[Optional['STPTenant']] = relationship('STPTenant', back_populates='STPOrganizationEnvironmentConfig')
    STPUIConfiguration_: Mapped[Optional['STPUIConfiguration']] = relationship('STPUIConfiguration', back_populates='STPOrganizationEnvironmentConfig')


class STPPartnerCommisionEarnings(Base):
    __tablename__ = 'STPPartnerCommisionEarnings'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='STPPartnerCommisionEarnings_fk0'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='STPPartnerCommisionEarnings_fk3'),
        PrimaryKeyConstraint('RecId', name='STPPartnerCommisionEarnings_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    CommissionAmount = mapped_column(Double(53), nullable=False)
    EarningStatus = mapped_column(Enum('Completed', 'Pending', 'Hold', 'Failed', name='earningstatus'), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    EarningId = mapped_column(String(20), server_default=text("('EARN-'::text || lpad((nextval('earn_id_seq'::regclass))::text, 3, '0'::text))"))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerCommisionEarnings')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPPartnerCommisionEarnings')


class STPPartnerCommissions(Base):
    __tablename__ = 'STPPartnerCommissions'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerCommissions_fk4'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerCommissions_fk1'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='PartnerCommissions_fk5'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='PartnerCommissions_fk0'),
        PrimaryKeyConstraint('RecId', name='STPPartnerCommissions_pk'),
        UniqueConstraint('PartnerId', 'TenantId', name='unique_partner_tenant_commission'),
        Index('partner_comission_mappiing', 'ProductId', 'TenantId', 'PartnerId', unique=True)
    )

    PartnerId = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    CommissionType = mapped_column(Enum('Fixed', 'Percentage', name='commissiontype'), nullable=False)
    ProductId = mapped_column(String(20), nullable=False)
    TenantId = mapped_column(Integer)
    Amount = mapped_column(Double(53))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    Percentage = mapped_column(Double(53))
    ProductName = mapped_column(String(50))

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', foreign_keys=[PartnerId], back_populates='STPPartnerCommissions')
    STPPartner1: Mapped['STPPartner'] = relationship('STPPartner', foreign_keys=[PartnerId], back_populates='STPPartnerCommissions_')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPPartnerCommissions')
    STPTenant_: Mapped[Optional['STPTenant']] = relationship('STPTenant', back_populates='STPPartnerCommissions')


class STPPartnerDeclarations(Base):
    __tablename__ = 'STPPartnerDeclarations'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerDeclarations_fk3'),
        PrimaryKeyConstraint('RecId', name='PartnerDeclarations_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    AgreedToTerms = mapped_column(Boolean)
    AgreedToPrivacy = mapped_column(Boolean)
    SubmissionDate = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    Signature = mapped_column(Text)

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerDeclarations')


class STPPartnerLegalAndBankDetails(Base):
    __tablename__ = 'STPPartnerLegalAndBankDetails'
    __table_args__ = (
        ForeignKeyConstraint(['BillingCurrency'], ['STPGlobalCurrencies.CurrencyCode'], name='PartnerLegalAndBankDetails_fk2'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerLegalAndBankDetails_fk4'),
        PrimaryKeyConstraint('RecId', name='PartnerLegalAndBankDetails_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    BankName = mapped_column(Text)
    AccountNumber = mapped_column(Text)
    BankAddress = mapped_column(Text)
    BillingCurrency = mapped_column(String(20))
    UploadCompanyRegistrationCertificate = mapped_column(LargeBinary)
    TaxDocument = mapped_column(LargeBinary)
    AgreementDocument = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    IFSCCode = mapped_column(String(150))
    SWIFTCode = mapped_column(String(150))

    STPGlobalCurrencies_: Mapped[Optional['STPGlobalCurrencies']] = relationship('STPGlobalCurrencies', back_populates='STPPartnerLegalAndBankDetails')
    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerLegalAndBankDetails')


class STPPartnerMarketing(Base):
    __tablename__ = 'STPPartnerMarketing'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerMarketing_fk3'),
        PrimaryKeyConstraint('RecId', name='PartnerMarketing_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    WillingToCoBrand = mapped_column(Boolean)
    MarketingStrategy = mapped_column(Text)
    SocialMediaHandles = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    UploadCompanyLogo = mapped_column(LargeBinary)

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerMarketing')


class STPPartnerPayouts(Base):
    __tablename__ = 'STPPartnerPayouts'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnerPayouts_fk1'),
        PrimaryKeyConstraint('RecId', name='PartnerPayouts_pk')
    )

    PayoutId = mapped_column(String(120), nullable=False, server_default=text("('PAY-'::text || (nextval('payout_id_seq'::regclass))::text)"))
    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    PartnerPayoutStatus = mapped_column(Enum('Success', 'Failed', 'Pending', 'Refunded', name='paymentstatus'), nullable=False)
    Amount = mapped_column(Double(53))
    PaymentMethod = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerPayouts')


class STPPartnerTechnicalCapabilities(Base):
    __tablename__ = 'STPPartnerTechnicalCapabilities'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='STPPartnerTechnicalCapabilities_fk3'),
        PrimaryKeyConstraint('RecId', name='STPPartnerTechnicalCapabilities_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    HasInHouseTeam = mapped_column(Boolean)
    CertifiedConsultants = mapped_column(Integer)
    PreferredTechStack = mapped_column(Text)
    FamiliarWithExpenseDomain = mapped_column(Boolean)
    IntegrationExpertise = mapped_column(Text)
    AvailableForSolutioning = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnerTechnicalCapabilities')


class STPPartnershipDetails(Base):
    __tablename__ = 'STPPartnershipDetails'
    __table_args__ = (
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PartnershipDetails_fk3'),
        PrimaryKeyConstraint('RecId', name='PartnershipDetails_pk')
    )

    PartnerId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    ProductId = mapped_column(String(120), nullable=False, server_default=text("'Product-001'::character varying"))
    TargetIndustries = mapped_column(Text)
    TargetGeographies = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))

    STPPartner_: Mapped['STPPartner'] = relationship('STPPartner', back_populates='STPPartnershipDetails')


class STPStates(Base):
    __tablename__ = 'STPStates'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], name='STPStates_fk0'),
        PrimaryKeyConstraint('RecId', name='STPStates_pk'),
        Index('States_Id_index', 'StateId', 'Country', unique=True)
    )

    StateId = mapped_column(String(90), nullable=False)
    StateName = mapped_column(String(90), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='STPStates')
    TAXTaxCodes: Mapped[List['TAXTaxCodes']] = relationship('TAXTaxCodes', uselist=True, back_populates='STPStates_')


class STPTenantProductMapping(Base):
    __tablename__ = 'STPTenantProductMapping'
    __table_args__ = (
        ForeignKeyConstraint(['Customer'], ['STPTenant.TenantId'], name='TenantProductMapping_fk6'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='TenantProductMapping_fk4'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='TenantProductMapping_fk0'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TenantProductMapping_fk5'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TenantProductMapping_fk3'),
        PrimaryKeyConstraint('RecId', name='STPTenantProductMapping_pkey'),
        Index('Tenant_product_mapping', 'ProductId', 'TenantId', unique=True)
    )

    ProductId = mapped_column(String(30), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    PaidBy = mapped_column(Enum('Partner', 'Other Customer', 'Customer', name='paidby'), nullable=False)
    AllowTransactionLogin = mapped_column(Boolean, server_default=text('false'))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    ProductName = mapped_column(String(50))
    PartnerId = mapped_column(String(120))
    Customer = mapped_column(Integer)

    STPTenant_: Mapped[Optional['STPTenant']] = relationship('STPTenant', foreign_keys=[Customer], back_populates='STPTenantProductMapping')
    STPPartner_: Mapped[Optional['STPPartner']] = relationship('STPPartner', back_populates='STPTenantProductMapping')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPTenantProductMapping')
    STPTenant1: Mapped['STPTenant'] = relationship('STPTenant', foreign_keys=[TenantId], back_populates='STPTenantProductMapping_')
    STPTenant2: Mapped['STPTenant'] = relationship('STPTenant', foreign_keys=[TenantId], back_populates='STPTenantProductMapping1')


class STPTrialTenants(Base):
    __tablename__ = 'STPTrialTenants'
    __table_args__ = (
        ForeignKeyConstraint(['ApiId'], ['STPApiConfiguration.RecId'], onupdate='CASCADE', name='TrialTenant_ApiId_FK'),
        ForeignKeyConstraint(['DataBaseId'], ['STPDataBaseTable.DataBaseId'], onupdate='CASCADE', name='TrialTenant_DataBaseId_FK'),
        ForeignKeyConstraint(['LocationId'], ['STPLocation.LocationId'], onupdate='CASCADE', name='TrialTenant_LocationId_FK'),
        ForeignKeyConstraint(['UiId'], ['STPUIConfiguration.RecId'], onupdate='CASCADE', name='TrialTenant_UiId_FK'),
        PrimaryKeyConstraint('RecId', name='STPTrialTenants_pkey'),
        UniqueConstraint('Domain', name='unique_trial_tenant_domain'),
        UniqueConstraint('EmailId', name='unique_trial_tenant_emailid'),
        UniqueConstraint('TenantId', name='unique_trial_tenant_id')
    )

    TenantId = mapped_column(Integer, nullable=False)
    TenantType = mapped_column(Enum('Business', 'Individual', name='tenanttype'), nullable=False)
    EmailId = mapped_column(String(180), nullable=False)
    PrimaryContactNumber = mapped_column(String(20), nullable=False)
    ContactFirstName = mapped_column(String(50), nullable=False)
    ContactLastName = mapped_column(String(50), nullable=False)
    CountryCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    Industries = mapped_column(Enum('InformationTechnology', 'HealthcareandPharmaceuticals', 'Manufacturing', 'ConstructionandInfrastructure', 'FinancialServices', 'RetailandE-Commerce', 'LogisticsandTransportation', 'Education', 'GovernmentandPublicSector', 'HospitalityandTourism', 'EnergyandUtilities', 'ProfessionalServices', 'Others', 'None', name='industries'), nullable=False)
    TenantName = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    AddressLine = mapped_column(String(300))
    State = mapped_column(String(30))
    Website = mapped_column(String(180))
    ContactMiddleName = mapped_column(String(50))
    TenantTypeSize = mapped_column(Enum('1-10', '11-50', '51-100', '101-250', '251-500', '500+', 'None', name='tenanttypesize'))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    DefaultCurrency = mapped_column(String(30))
    Domain = mapped_column(String(120))
    TenantStatus = mapped_column(Enum('Active', 'In Active', 'On Hold', name='tenantstatus'))
    CurrencyList = mapped_column(Text)
    ProductId = mapped_column(String(30))
    PrimaryContactDesignation = mapped_column(String(60))
    OtherIndustry = mapped_column(Text)
    LocationId = mapped_column(String(20))
    ApiId = mapped_column(Integer)
    UiId = mapped_column(Integer)
    DataBaseId = mapped_column(String(20))

    STPApiConfiguration_: Mapped[Optional['STPApiConfiguration']] = relationship('STPApiConfiguration', back_populates='STPTrialTenants')
    STPDataBaseTable_: Mapped[Optional['STPDataBaseTable']] = relationship('STPDataBaseTable', back_populates='STPTrialTenants')
    STPLocation_: Mapped[Optional['STPLocation']] = relationship('STPLocation', back_populates='STPTrialTenants')
    STPUIConfiguration_: Mapped[Optional['STPUIConfiguration']] = relationship('STPUIConfiguration', back_populates='STPTrialTenants')


class STPUserProfilePics(Base):
    __tablename__ = 'STPUserProfilePics'
    __table_args__ = (
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='STPUserProfilePics_fk3'),
        PrimaryKeyConstraint('RecId', name='STPUserProfilePics_pk')
    )

    UserId = mapped_column(String(120), nullable=False)
    ProfilePicture = mapped_column(LargeBinary, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    UserName = mapped_column(String(120))

    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPUserProfilePics')


class TAXTaxGroups(Base):
    __tablename__ = 'TAXTaxGroups'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], name='TAXTaxGroups_fk0'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TAXTaxGroups_fk3'),
        PrimaryKeyConstraint('RecId', name='TAXTaxGroups_pk'),
        UniqueConstraint('TaxGroupId', name='unique_TaxGroupId'),
        Index('TaxGroupId_TenantId_index', 'TaxGroupId', 'TenantId', unique=True)
    )

    TaxGroupId = mapped_column(String(20), nullable=False)
    TaxGroup = mapped_column(String(25), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(250))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='TAXTaxGroups')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='TAXTaxGroups')
    STPSubscriptionPlans: Mapped[List['STPSubscriptionPlans']] = relationship('STPSubscriptionPlans', uselist=True, back_populates='TAXTaxGroups_')
    TAXTaxCodeMappings: Mapped[List['TAXTaxCodeMappings']] = relationship('TAXTaxCodeMappings', uselist=True, back_populates='TAXTaxGroups_')


class TAXTaxGroupsGlobal(Base):
    __tablename__ = 'TAXTaxGroupsGlobal'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], name='TAXTaxGroupsGlobal_fk0'),
        PrimaryKeyConstraint('RecId', name='TAXTaxGroupsGlobal_pk'),
        UniqueConstraint('TaxGroup', name='TAXTaxGroupsGlobal_TaxGroup_key'),
        UniqueConstraint('TaxGroupId', name='TAXTaxGroupsGlobal_TaxGroupId_key')
    )

    TaxGroupId = mapped_column(String(20), nullable=False)
    TaxGroup = mapped_column(String(25), nullable=False)
    Description = mapped_column(String(250), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='TAXTaxGroupsGlobal')


class Ratelimit(Base):
    __tablename__ = 'ratelimit'
    __table_args__ = (
        ForeignKeyConstraint(['tier_id'], ['tier.id'], name='ratelimit_tier_id_fkey'),
        PrimaryKeyConstraint('id', name='ratelimit_pkey')
    )

    path = mapped_column(String, nullable=False)
    limit = mapped_column(Integer, nullable=False)
    period = mapped_column(Integer, nullable=False)
    id = mapped_column(Integer)
    tier_id = mapped_column(Integer, nullable=False)
    created_at = mapped_column(DateTime, nullable=False)
    name = mapped_column(String)
    updated_at = mapped_column(DateTime)

    tier: Mapped['Tier'] = relationship('Tier', back_populates='ratelimit')


class STPNotificationPreferences(Base):
    __tablename__ = 'STPNotificationPreferences'
    __table_args__ = (
        ForeignKeyConstraint(['EmailTemplate'], ['STPEmailTemplate.TemplateId'], onupdate='CASCADE', name='STPOrgNotificationPrefferances_fk2'),
        ForeignKeyConstraint(['NotificationTypeId'], ['STPNotificationTypes.NotificationTypeId'], onupdate='CASCADE', name='STPOrgNotificationPrefferances_fk0'),
        PrimaryKeyConstraint('RecId', name='STPOrgNotificationPrefferances_pk')
    )

    NotificationTypeId = mapped_column(String(20), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    EmailTemplate = mapped_column(String(30))
    NotificationMessage = mapped_column(Text)
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPEmailTemplate_: Mapped[Optional['STPEmailTemplate']] = relationship('STPEmailTemplate', back_populates='STPNotificationPreferences')
    STPNotificationTypes_: Mapped['STPNotificationTypes'] = relationship('STPNotificationTypes', back_populates='STPNotificationPreferences')


class STPSubscriptionPlans(Base):
    __tablename__ = 'STPSubscriptionPlans'
    __table_args__ = (
        ForeignKeyConstraint(['MetricsId'], ['STPMetrics.MetricsId'], name='SubscriptionPlans_fk5'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='SubscriptionPlans_fk6'),
        ForeignKeyConstraint(['TaxGroupId'], ['TAXTaxGroups.TaxGroupId'], name='SubscriptionPlans_fk4'),
        PrimaryKeyConstraint('RecId', name='STPSubscriptionPlans_pk'),
        UniqueConstraint('PlanId', name='unique_planid'),
        Index('idx_subscriptionplans_createdby', 'CreatedBy'),
        Index('idx_subscriptionplans_metricsid', 'MetricsId'),
        Index('idx_subscriptionplans_modifiedby', 'ModifiedBy'),
        Index('idx_subscriptionplans_taxgroupid', 'TaxGroupId'),
        Index('subscripitionplan', 'Name', 'ProductId', unique=True)
    )

    PlanId = mapped_column(String(120), nullable=False, server_default=text("('PLAN-'::text || (nextval('subscriptionplans_id_seq'::regclass))::text)"))
    Name = mapped_column(String(120), nullable=False)
    Price = mapped_column(Double(53), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    PricingType = mapped_column(Enum('Fixed', 'Per-User', 'Usage-Based', name='pricingtype'), nullable=False)
    DurationUnit = mapped_column(Enum('Days', 'Months', 'Years', 'NULL', name='durationunit'), nullable=False)
    PlanType = mapped_column(Enum('Standard', 'Custom', name='plantype'), nullable=False)
    SubscriptionType = mapped_column(Enum('Subscription', 'One-Time', name='subscriptiontype'), nullable=False)
    ProductId = mapped_column(String(20), nullable=False)
    ModuleAccess = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    Duration = mapped_column(Integer)
    MaxUsers = mapped_column(Integer)
    TaxGroupId = mapped_column(String(20))
    MetricsId = mapped_column(String(50))
    ProductName = mapped_column(String(50))

    STPMetrics_: Mapped[Optional['STPMetrics']] = relationship('STPMetrics', back_populates='STPSubscriptionPlans')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPSubscriptionPlans')
    TAXTaxGroups_: Mapped[Optional['TAXTaxGroups']] = relationship('TAXTaxGroups', back_populates='STPSubscriptionPlans')
    STPDiscounts: Mapped[List['STPDiscounts']] = relationship('STPDiscounts', uselist=True, back_populates='STPSubscriptionPlans_')
    STPTenantSubscriptions: Mapped[List['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', uselist=True, back_populates='STPSubscriptionPlans_')


class TAXTaxCodes(Base):
    __tablename__ = 'TAXTaxCodes'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], name='TAXTaxCodes_fk1'),
        ForeignKeyConstraint(['State', 'Country'], ['STPStates.StateId', 'STPStates.Country'], name='TAXTaxCodes_fk2'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TAXTaxCodes_fk5'),
        PrimaryKeyConstraint('RecId', name='TAXTaxCodes_pk'),
        Index('Codes_TaxCode_index', 'TaxCode', 'TenantId', unique=True)
    )

    TaxCode = mapped_column(String(20), nullable=False)
    ApplyTaxOn = mapped_column(Enum('BasePrice', 'Discounted', 'Price', name='applytaxon'), nullable=False)
    TaxCalculationMethod = mapped_column(Enum('Simple', 'Compound', 'Surcharge', name='taxcalculationmethod'), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(250))
    TaxPercentage = mapped_column(Double(53))
    FlatRate = mapped_column(Double(53))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    State = mapped_column(String(90))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='TAXTaxCodes')
    STPStates_: Mapped[Optional['STPStates']] = relationship('STPStates', back_populates='TAXTaxCodes')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='TAXTaxCodes')
    TAXTaxCodeMappings: Mapped[List['TAXTaxCodeMappings']] = relationship('TAXTaxCodeMappings', uselist=True, back_populates='TAXTaxCodes_')
    TAXTaxValues: Mapped[List['TAXTaxValues']] = relationship('TAXTaxValues', uselist=True, back_populates='TAXTaxCodes_')


class STPDiscounts(Base):
    __tablename__ = 'STPDiscounts'
    __table_args__ = (
        ForeignKeyConstraint(['PlanId'], ['STPSubscriptionPlans.PlanId'], name='Discounts_fk0'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='Discounts_fk4'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='Discounts_fk3'),
        PrimaryKeyConstraint('RecId', name='STPDiscounts_pkey'),
        UniqueConstraint('DiscountID', name='unique_discount_id'),
        UniqueConstraint('DiscountName', name='unique_discount_name'),
        Index('idx_discount_id', 'DiscountID', unique=True),
        Index('idx_discount_tenant', 'TenantId')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DiscountName = mapped_column(String(120), nullable=False)
    ProductId = mapped_column(String(20), nullable=False)
    DiscountID = mapped_column(String(30), server_default=text("('DISCOUNT-'::text || (nextval('discount_id_seq'::regclass))::text)"))
    PlanId = mapped_column(String(120))
    DiscountType = mapped_column(Enum('Percentage', 'Amount', name='discounttype'))
    StartDate = mapped_column(DateTime)
    EndDate = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    Percentage = mapped_column(Double(53))
    Amount = mapped_column(Double(53))
    ProductName = mapped_column(String(50))

    STPSubscriptionPlans_: Mapped[Optional['STPSubscriptionPlans']] = relationship('STPSubscriptionPlans', back_populates='STPDiscounts')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPDiscounts')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='STPDiscounts')


class STPTenantSubscriptions(Base):
    __tablename__ = 'STPTenantSubscriptions'
    __table_args__ = (
        ForeignKeyConstraint(['Customer'], ['STPTenant.TenantId'], name='TenantSubscriptions_fk3'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='TenantSubscriptions_fk2'),
        ForeignKeyConstraint(['PlanId'], ['STPSubscriptionPlans.PlanId'], name='TenantSubscriptions_fk0'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='TenantSubscriptions_fk4'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TenantSubscriptions_fk1'),
        PrimaryKeyConstraint('RecId', name='TenantSubscriptions_pk'),
        Index('idx_tenantsubscriptions_partnerid', 'PartnerId'),
        Index('idx_tenantsubscriptions_planid', 'PlanId'),
        Index('idx_tenantsubscriptions_tenantid', 'TenantId')
    )

    TenantId = mapped_column(Integer, nullable=False)
    PlanId = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    PaidBy = mapped_column(Enum('Partner', 'Other Customer', 'Customer', name='paidby'), nullable=False)
    PaymentMethod = mapped_column(Enum('Credit Card', 'PayPal', 'Stripe', 'Razor pay', name='paymentmethod'), nullable=False)
    ProductId = mapped_column(String(20), nullable=False)
    StartDate = mapped_column(DateTime)
    EndDate = mapped_column(DateTime)
    TenantSubscriptionStatus = mapped_column(Enum('Active', 'Expired', 'Cancelled', name='tenantsubscriptionstatus'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    PartnerId = mapped_column(String(120))
    Customer = mapped_column(Integer)
    ProductName = mapped_column(String(50))

    STPTenant_: Mapped[Optional['STPTenant']] = relationship('STPTenant', foreign_keys=[Customer], back_populates='STPTenantSubscriptions')
    STPPartner_: Mapped[Optional['STPPartner']] = relationship('STPPartner', back_populates='STPTenantSubscriptions')
    STPSubscriptionPlans_: Mapped['STPSubscriptionPlans'] = relationship('STPSubscriptionPlans', back_populates='STPTenantSubscriptions')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPTenantSubscriptions')
    STPTenant1: Mapped['STPTenant'] = relationship('STPTenant', foreign_keys=[TenantId], back_populates='STPTenantSubscriptions_')
    STPPayments: Mapped[List['STPPayments']] = relationship('STPPayments', uselist=True, back_populates='STPTenantSubscriptions_')


class TAXTaxCodeMappings(Base):
    __tablename__ = 'TAXTaxCodeMappings'
    __table_args__ = (
        ForeignKeyConstraint(['TaxCodeId', 'TenantId'], ['TAXTaxCodes.TaxCode', 'TAXTaxCodes.TenantId'], name='TAXTaxCodeMapping_fk1'),
        ForeignKeyConstraint(['TaxGroupId', 'TenantId'], ['TAXTaxGroups.TaxGroupId', 'TAXTaxGroups.TenantId'], name='TAXTaxCodeMapping_fk0'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TAXTaxCodeMapping_fk4'),
        PrimaryKeyConstraint('RecId', name='TAXTaxCodeMapping_pk'),
        Index('TaxCodeMapping_TaxGroupId_index', 'TaxGroupId', 'TaxCodeId', 'TenantId', unique=True)
    )

    TaxGroupId = mapped_column(String(20), nullable=False)
    TaxCodeId = mapped_column(String(20), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    TAXTaxCodes_: Mapped['TAXTaxCodes'] = relationship('TAXTaxCodes', back_populates='TAXTaxCodeMappings')
    TAXTaxGroups_: Mapped['TAXTaxGroups'] = relationship('TAXTaxGroups', back_populates='TAXTaxCodeMappings')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='TAXTaxCodeMappings')


class TAXTaxValues(Base):
    __tablename__ = 'TAXTaxValues'
    __table_args__ = (
        ForeignKeyConstraint(['TaxCodeId', 'TenantId'], ['TAXTaxCodes.TaxCode', 'TAXTaxCodes.TenantId'], name='TAXTaxValues_fk0'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='TAXTaxValues_fk3'),
        PrimaryKeyConstraint('RecId', name='TAXTaxValues_pk'),
        Index('TaxValues_TaxValueId_index', 'TaxValueId', 'TaxCodeId', 'TenantId', unique=True)
    )

    TaxCodeId = mapped_column(String(20), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    TenantId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    TaxValueId = mapped_column(String(30), server_default=text("('TAXVALUE-'::text || (nextval('taxvalues_id_seq'::regclass))::text)"))
    MinimumAmount = mapped_column(Double(53))
    MaximumAmount = mapped_column(Double(53))
    TaxPercentage = mapped_column(Double(53))
    FlatRate = mapped_column(Double(53))
    Cumulative = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    TAXTaxCodes_: Mapped['TAXTaxCodes'] = relationship('TAXTaxCodes', back_populates='TAXTaxValues')
    STPTenant_: Mapped['STPTenant'] = relationship('STPTenant', back_populates='TAXTaxValues')


class STPPayments(Base):
    __tablename__ = 'STPPayments'
    __table_args__ = (
        ForeignKeyConstraint(['Currency'], ['STPGlobalCurrencies.CurrencyCode'], name='PaymentsTable_fk3'),
        ForeignKeyConstraint(['Customer'], ['STPTenant.TenantId'], name='PaymentsTable_fk5'),
        ForeignKeyConstraint(['PartnerId'], ['STPPartner.PartnerId'], name='PaymentsTable_fk2'),
        ForeignKeyConstraint(['ProductId'], ['STPProduct.ProductId'], name='PaymentsTable_fk6'),
        ForeignKeyConstraint(['RefRecId'], ['STPTenantSubscriptions.RecId'], name='PaymentsTable_fk4'),
        ForeignKeyConstraint(['TenantId'], ['STPTenant.TenantId'], name='PaymentsTable_fk1'),
        PrimaryKeyConstraint('RecId', name='PaymentsTable_pk')
    )

    TenantId = mapped_column(Integer, nullable=False)
    PaymentMethod = mapped_column(Enum('Credit Card', 'PayPal', 'Stripe', 'Razor pay', name='paymentmethod'), nullable=False)
    RecId = mapped_column(Integer)
    Currency = mapped_column(String(30), nullable=False)
    ProductId = mapped_column(String(20), nullable=False)
    Amount = mapped_column(Double(53))
    PaymentStatus = mapped_column(Enum('Success', 'Failed', 'Pending', 'Refunded', name='paymentstatus'))
    TransactionId = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    PartnerId = mapped_column(String(120))
    InvoiceId = mapped_column(Text)
    PaymentGatewayResponse = mapped_column(Text)
    RefRecId = mapped_column(Integer)
    PaymentIntentId = mapped_column(String(255))
    Customer = mapped_column(Integer)
    ProductName = mapped_column(String(50))

    STPGlobalCurrencies_: Mapped['STPGlobalCurrencies'] = relationship('STPGlobalCurrencies', back_populates='STPPayments')
    STPTenant_: Mapped[Optional['STPTenant']] = relationship('STPTenant', foreign_keys=[Customer], back_populates='STPPayments')
    STPPartner_: Mapped[Optional['STPPartner']] = relationship('STPPartner', back_populates='STPPayments')
    STPProduct_: Mapped['STPProduct'] = relationship('STPProduct', back_populates='STPPayments')
    STPTenantSubscriptions_: Mapped[Optional['STPTenantSubscriptions']] = relationship('STPTenantSubscriptions', back_populates='STPPayments')
    STPTenant1: Mapped['STPTenant'] = relationship('STPTenant', foreign_keys=[TenantId], back_populates='STPPayments_')
