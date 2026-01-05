from typing import List, Optional

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Enum, ForeignKeyConstraint, Index, Integer, JSON, LargeBinary, PrimaryKeyConstraint, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship
from sqlalchemy.orm.base import Mapped

Base = declarative_base()


class STPChannels(Base):
    __tablename__ = 'STPChannels'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Channels_pk'),
        UniqueConstraint('ChannelId', name='STPChannels_ChannelId_key')
    )

    RecId = mapped_column(Integer)
    ChannelId = mapped_column(String(30))
    ChannelName = mapped_column(String(100))
    Icon = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPProvider: Mapped[List['STPProvider']] = relationship('STPProvider', uselist=True, back_populates='STPChannels_')
    STPTemplates: Mapped[List['STPTemplates']] = relationship('STPTemplates', uselist=True, back_populates='STPChannels_')
    DigiCommLimitOverride: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, back_populates='STPChannels_')
    DigiCommSenderIdentity: Mapped[List['DigiCommSenderIdentity']] = relationship('DigiCommSenderIdentity', uselist=True, back_populates='STPChannels_')
    STPNotifications: Mapped[List['STPNotifications']] = relationship('STPNotifications', uselist=True, back_populates='STPChannels_')
    STPOrgTemplates: Mapped[List['STPOrgTemplates']] = relationship('STPOrgTemplates', uselist=True, back_populates='STPChannels_')
    DigiCommLimitProfileRule: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, back_populates='STPChannels_')
    STPNotificationLogs: Mapped[List['STPNotificationLogs']] = relationship('STPNotificationLogs', uselist=True, back_populates='STPChannels_')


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
    DefaultLanguageId = mapped_column(String(20))
    DefaultCurrencyId = mapped_column(String(30))
    DefaultTimezoneId = mapped_column(Text)
    Capital = mapped_column(String(30))
    Region = mapped_column(String(50))
    FlagUrl = mapped_column(String(250))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    TimezoneValue = mapped_column(String(30))

    STPStates: Mapped[List['STPStates']] = relationship('STPStates', uselist=True, back_populates='STPCountries_')
    STPOrganization: Mapped[List['STPOrganization']] = relationship('STPOrganization', uselist=True, back_populates='STPCountries_')


class STPGlobalLanguages(Base):
    __tablename__ = 'STPGlobalLanguages'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='STPGlobalLanguages_pk'),
        UniqueConstraint('ISOCode', name='STPGlobalLanguages_ISOCode_key'),
        UniqueConstraint('LanguageId', name='STPGlobalLanguages_LanguageId_key'),
        UniqueConstraint('LanguageName', name='STPGlobalLanguages_LanguageName_key')
    )

    LanguageId = mapped_column(String(20), nullable=False)
    LanguageName = mapped_column(String(30), nullable=False)
    ISOCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPOrganizationSettings: Mapped[List['STPOrganizationSettings']] = relationship('STPOrganizationSettings', uselist=True, back_populates='STPGlobalLanguages_')
    STPUserSettings: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, back_populates='STPGlobalLanguages_')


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

    STPOrganizationSettings: Mapped[List['STPOrganizationSettings']] = relationship('STPOrganizationSettings', uselist=True, back_populates='STPTimezones_')
    STPUserSettings: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, back_populates='STPTimezones_')


class STPProvider(Base):
    __tablename__ = 'STPProvider'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelId'], ['STPChannels.ChannelId'], onupdate='CASCADE', name='Provider_fk0'),
        PrimaryKeyConstraint('RecId', name='Provider_pk'),
        UniqueConstraint('ProviderId', name='STPProviderProviderId_key')
    )

    RecId = mapped_column(Integer)
    ProviderId = mapped_column(String(30))
    Name = mapped_column(String(100))
    ChannelId = mapped_column(String(30))
    Icon = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    WebHookSupport = mapped_column(Boolean, server_default=text('false'))

    STPChannels_: Mapped[Optional['STPChannels']] = relationship('STPChannels', back_populates='STPProvider')
    STPProviderConnectionSettings: Mapped[List['STPProviderConnectionSettings']] = relationship('STPProviderConnectionSettings', uselist=True, back_populates='STPProvider_')
    DigiCommLimitOverride: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, back_populates='STPProvider_')
    DigiCommSenderIdentity: Mapped[List['DigiCommSenderIdentity']] = relationship('DigiCommSenderIdentity', uselist=True, back_populates='STPProvider_')
    STPORGProviderConnectionDetails: Mapped[List['STPORGProviderConnectionDetails']] = relationship('STPORGProviderConnectionDetails', uselist=True, back_populates='STPProvider_')
    DigiCommLimitProfileRule: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, back_populates='STPProvider_')


class STPStates(Base):
    __tablename__ = 'STPStates'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], onupdate='CASCADE', name='STPStates_fk0'),
        PrimaryKeyConstraint('RecId', name='STPStates_pk'),
        Index('States_Id_index', 'StateId', 'Country', unique=True)
    )

    StateId = mapped_column(String(90), nullable=False)
    StateName = mapped_column(String(90), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='STPStates')
    STPOrganization: Mapped[List['STPOrganization']] = relationship('STPOrganization', uselist=True, back_populates='STPStates_')


class STPTemplates(Base):
    __tablename__ = 'STPTemplates'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelRecId'], ['STPChannels.RecId'], onupdate='CASCADE', name='Templates_fk0'),
        PrimaryKeyConstraint('RecId', name='Templates_pk')
    )

    RecId = mapped_column(Integer)
    TemplateName = mapped_column(String(80))
    ChannelRecId = mapped_column(Integer)
    Subject = mapped_column(Text)
    Content = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped[Optional['STPChannels']] = relationship('STPChannels', back_populates='STPTemplates')
    STPOrgTemplates: Mapped[List['STPOrgTemplates']] = relationship('STPOrgTemplates', uselist=True, back_populates='STPTemplates_')


class STPOrganization(Base):
    __tablename__ = 'STPOrganization'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['STPCountries.CountryCode'], onupdate='CASCADE', name='STPOrganization_fk0'),
        ForeignKeyConstraint(['State', 'Country'], ['STPStates.StateId', 'STPStates.Country'], onupdate='CASCADE', name='STPOrganization_fk2'),
        PrimaryKeyConstraint('RecId', name='STPOrganization_pk'),
        UniqueConstraint('OrganizationId', name='STPOrganization_OrganizationId_key')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    OrganizationName = mapped_column(String(120), nullable=False)
    OrganizationType = mapped_column(Enum('Business', 'Individual', name='organizationtype'), nullable=False)
    Industries = mapped_column(Enum('InformationTechnology', 'HealthcareandPharmaceuticals', 'Manufacturing', 'ConstructionandInfrastructure', 'FinancialServices', 'RetailandE-Commerce', 'LogisticsandTransportation', 'Education', 'GovernmentandPublicSector', 'HospitalityandTourism', 'EnergyandUtilities', 'ProfessionalServices', 'Others', 'None', name='industries'), nullable=False)
    OrganizationSize = mapped_column(Enum('1-10', '11-50', '51-100', '101-250', '251-500', '500+', 'None', name='organizationtypesize'), nullable=False)
    ContactFirstName = mapped_column(String(50), nullable=False)
    PrimaryContactNumber = mapped_column(String(20), nullable=False)
    BillingContactEmailId = mapped_column(String(180), nullable=False)
    BillingContactNumber = mapped_column(String(20), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    PrimaryContact = mapped_column(String(125), nullable=False)
    AddressLine1 = mapped_column(String(300))
    AddressLine2 = mapped_column(String(300))
    City = mapped_column(String(20))
    RegistrationNumber = mapped_column(String(20))
    ZipCode = mapped_column(String(40))
    ContactName = mapped_column(String(120))
    Website = mapped_column(String(180))
    PrimaryContactName = mapped_column(String(120))
    ContactMiddleName = mapped_column(String(50))
    ContactLastName = mapped_column(String(50))
    PrimaryContactEmailId = mapped_column(String(180))
    PrimaryContactDesignation = mapped_column(String(60))
    BillingFirstName = mapped_column(String(50))
    BillingMiddleName = mapped_column(String(50))
    BillingLastName = mapped_column(String(50))
    BillingContactDesignation = mapped_column(String(60))
    CompanyRegistrationNo = mapped_column(String(45))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    State = mapped_column(String(90))

    STPCountries_: Mapped['STPCountries'] = relationship('STPCountries', back_populates='STPOrganization')
    STPStates_: Mapped[Optional['STPStates']] = relationship('STPStates', back_populates='STPOrganization')
    STPUsersList: Mapped[List['STPUsersList']] = relationship('STPUsersList', uselist=True, back_populates='STPOrganization_')
    SYSMessageLogs: Mapped[List['SYSMessageLogs']] = relationship('SYSMessageLogs', uselist=True, back_populates='STPOrganization_')
    SYSMessageMetrics: Mapped[List['SYSMessageMetrics']] = relationship('SYSMessageMetrics', uselist=True, back_populates='STPOrganization_')
    SYSMessageQueue: Mapped[List['SYSMessageQueue']] = relationship('SYSMessageQueue', uselist=True, back_populates='STPOrganization_')
    DigiCommLimitOverride: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, back_populates='STPOrganization_')
    DigiCommLimitProfile: Mapped[List['DigiCommLimitProfile']] = relationship('DigiCommLimitProfile', uselist=True, back_populates='STPOrganization_')
    DigiCommSenderIdentity: Mapped[List['DigiCommSenderIdentity']] = relationship('DigiCommSenderIdentity', uselist=True, back_populates='STPOrganization_')
    STPNotifications: Mapped[List['STPNotifications']] = relationship('STPNotifications', uselist=True, back_populates='STPOrganization_')
    STPORGProviderConnectionDetails: Mapped[List['STPORGProviderConnectionDetails']] = relationship('STPORGProviderConnectionDetails', uselist=True, back_populates='STPOrganization_')
    STPOrgProviderConnectionSettingsHeader: Mapped[List['STPOrgProviderConnectionSettingsHeader']] = relationship('STPOrgProviderConnectionSettingsHeader', uselist=True, back_populates='STPOrganization_')
    STPOrgTemplates: Mapped[List['STPOrgTemplates']] = relationship('STPOrgTemplates', uselist=True, back_populates='STPOrganization_')
    STPOrganizationProfile: Mapped[List['STPOrganizationProfile']] = relationship('STPOrganizationProfile', uselist=True, back_populates='STPOrganization_')
    STPOrganizationSettings: Mapped[List['STPOrganizationSettings']] = relationship('STPOrganizationSettings', uselist=True, back_populates='STPOrganization_')
    STPUserLog: Mapped[List['STPUserLog']] = relationship('STPUserLog', uselist=True, back_populates='STPOrganization_')
    STPUserProfilePics: Mapped[List['STPUserProfilePics']] = relationship('STPUserProfilePics', uselist=True, back_populates='STPOrganization_')
    STPUserSettings: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, back_populates='STPOrganization_')
    SYSDeadLetter: Mapped[List['SYSDeadLetter']] = relationship('SYSDeadLetter', uselist=True, back_populates='STPOrganization_')
    DigiCommLimitProfileRule: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, back_populates='STPOrganization_')
    STPNotificationLogs: Mapped[List['STPNotificationLogs']] = relationship('STPNotificationLogs', uselist=True, back_populates='STPOrganization_')
    STPOrgProviderConnectionSettingsLines: Mapped[List['STPOrgProviderConnectionSettingsLines']] = relationship('STPOrgProviderConnectionSettingsLines', uselist=True, back_populates='STPOrganization_')


class STPProviderConnectionSettings(Base):
    __tablename__ = 'STPProviderConnectionSettings'
    __table_args__ = (
        ForeignKeyConstraint(['ProviderId'], ['STPProvider.ProviderId'], onupdate='CASCADE', name='ProviderConnectionSettings_fk0'),
        PrimaryKeyConstraint('RecId', name='ProviderConnectionSettings_pk')
    )

    ProviderConnectionSettingsType = mapped_column(Enum('Text', 'Boolean', 'Number', 'Date', 'Select', 'Multi-Select', name='providerconnectionsettingstype'), nullable=False)
    RecId = mapped_column(Integer)
    ProviderId = mapped_column(String(30))
    Key = mapped_column(String(250))
    Label = mapped_column(String(250))
    IsRequired = mapped_column(Boolean)
    IsEncrypted = mapped_column(Boolean)
    HelpText = mapped_column(Text)
    DisplayOrder = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPProvider_: Mapped[Optional['STPProvider']] = relationship('STPProvider', back_populates='STPProviderConnectionSettings')
    STPOrgProviderConnectionSettingsHeader: Mapped[List['STPOrgProviderConnectionSettingsHeader']] = relationship('STPOrgProviderConnectionSettingsHeader', uselist=True, back_populates='STPProviderConnectionSettings_')


class STPUsersList(Base):
    __tablename__ = 'STPUsersList'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUsers_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUsers_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPUsers_fk2'),
        PrimaryKeyConstraint('RecId', name='STPUsers_pk'),
        Index('User_Id_index', 'UserId', 'OrganizationId', unique=True)
    )

    UserId = mapped_column(String(120), nullable=False)
    UserName = mapped_column(String(120), nullable=False)
    Email = mapped_column(String(300), nullable=False)
    UserRole = mapped_column(Enum('Admin', 'User', 'StayConnectAdmin', 'Others', name='userrole'), nullable=False)
    UserStatus = mapped_column(Enum('Created', 'SentInvitation', 'ResentInvitation', 'Registered', 'PasswordReset', name='userstatus'), nullable=False)
    TourStatus = mapped_column(Enum('Active', 'Completed', 'Requested', name='tourstatus'), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    PasswordHash = mapped_column(String(60))
    IsSuperAdmin = mapped_column(Boolean, server_default=text('false'))
    CreatedBy = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    # STPUsersList: Mapped[Optional['STPUsersList']] = relationship('STPUsersList', remote_side=[RecId], foreign_keys=[CreatedBy, OrganizationId], back_populates='STPUsersList_reverse')
    # STPUsersList_reverse: Mapped[List['STPUsersList']] = relationship('STPUsersList', uselist=True, remote_side=[CreatedBy, OrganizationId], foreign_keys=[CreatedBy, OrganizationId], back_populates='STPUsersList')
    # STPUsersList_: Mapped[Optional['STPUsersList']] = relationship('STPUsersList', remote_side=[RecId], foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPUsersList__reverse')
    # STPUsersList__reverse: Mapped[List['STPUsersList']] = relationship('STPUsersList', uselist=True, remote_side=[ModifiedBy, OrganizationId], foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPUsersList_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPUsersList')
    DigiCommLimitOverride: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, foreign_keys='[DigiCommLimitOverride.CreatedBy, DigiCommLimitOverride.OrganizationId]', back_populates='STPUsersList_')
    DigiCommLimitOverride_: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, foreign_keys='[DigiCommLimitOverride.ModifiedBy, DigiCommLimitOverride.OrganizationId]', back_populates='STPUsersList1')
    DigiCommLimitProfile: Mapped[List['DigiCommLimitProfile']] = relationship('DigiCommLimitProfile', uselist=True, foreign_keys='[DigiCommLimitProfile.CreatedBy, DigiCommLimitProfile.OrganizationId]', back_populates='STPUsersList_')
    DigiCommLimitProfile_: Mapped[List['DigiCommLimitProfile']] = relationship('DigiCommLimitProfile', uselist=True, foreign_keys='[DigiCommLimitProfile.ModifiedBy, DigiCommLimitProfile.OrganizationId]', back_populates='STPUsersList1')
    DigiCommSenderIdentity: Mapped[List['DigiCommSenderIdentity']] = relationship('DigiCommSenderIdentity', uselist=True, foreign_keys='[DigiCommSenderIdentity.CreatedBy, DigiCommSenderIdentity.OrganizationId]', back_populates='STPUsersList_')
    DigiCommSenderIdentity_: Mapped[List['DigiCommSenderIdentity']] = relationship('DigiCommSenderIdentity', uselist=True, foreign_keys='[DigiCommSenderIdentity.ModifiedBy, DigiCommSenderIdentity.OrganizationId]', back_populates='STPUsersList1')
    STPNotifications: Mapped[List['STPNotifications']] = relationship('STPNotifications', uselist=True, foreign_keys='[STPNotifications.CreatedBy, STPNotifications.OrganizationId]', back_populates='STPUsersList_')
    STPNotifications_: Mapped[List['STPNotifications']] = relationship('STPNotifications', uselist=True, foreign_keys='[STPNotifications.ModifiedBy, STPNotifications.OrganizationId]', back_populates='STPUsersList1')
    STPORGProviderConnectionDetails: Mapped[List['STPORGProviderConnectionDetails']] = relationship('STPORGProviderConnectionDetails', uselist=True, foreign_keys='[STPORGProviderConnectionDetails.CreatedBy, STPORGProviderConnectionDetails.OrganizationId]', back_populates='STPUsersList_')
    STPORGProviderConnectionDetails_: Mapped[List['STPORGProviderConnectionDetails']] = relationship('STPORGProviderConnectionDetails', uselist=True, foreign_keys='[STPORGProviderConnectionDetails.ModifiedBy, STPORGProviderConnectionDetails.OrganizationId]', back_populates='STPUsersList1')
    STPOrgProviderConnectionSettingsHeader: Mapped[List['STPOrgProviderConnectionSettingsHeader']] = relationship('STPOrgProviderConnectionSettingsHeader', uselist=True, foreign_keys='[STPOrgProviderConnectionSettingsHeader.CreatedBy, STPOrgProviderConnectionSettingsHeader.OrganizationId]', back_populates='STPUsersList_')
    STPOrgProviderConnectionSettingsHeader_: Mapped[List['STPOrgProviderConnectionSettingsHeader']] = relationship('STPOrgProviderConnectionSettingsHeader', uselist=True, foreign_keys='[STPOrgProviderConnectionSettingsHeader.ModifiedBy, STPOrgProviderConnectionSettingsHeader.OrganizationId]', back_populates='STPUsersList1')
    STPOrgTemplates: Mapped[List['STPOrgTemplates']] = relationship('STPOrgTemplates', uselist=True, foreign_keys='[STPOrgTemplates.CreatedBy, STPOrgTemplates.OrganizationId]', back_populates='STPUsersList_')
    STPOrgTemplates_: Mapped[List['STPOrgTemplates']] = relationship('STPOrgTemplates', uselist=True, foreign_keys='[STPOrgTemplates.ModifiedBy, STPOrgTemplates.OrganizationId]', back_populates='STPUsersList1')
    STPOrganizationProfile: Mapped[List['STPOrganizationProfile']] = relationship('STPOrganizationProfile', uselist=True, foreign_keys='[STPOrganizationProfile.CreatedBy, STPOrganizationProfile.OrganizationId]', back_populates='STPUsersList_')
    STPOrganizationProfile_: Mapped[List['STPOrganizationProfile']] = relationship('STPOrganizationProfile', uselist=True, foreign_keys='[STPOrganizationProfile.ModifiedBy, STPOrganizationProfile.OrganizationId]', back_populates='STPUsersList1')
    STPOrganizationSettings: Mapped[List['STPOrganizationSettings']] = relationship('STPOrganizationSettings', uselist=True, foreign_keys='[STPOrganizationSettings.CreatedBy, STPOrganizationSettings.OrganizationId]', back_populates='STPUsersList_')
    STPOrganizationSettings_: Mapped[List['STPOrganizationSettings']] = relationship('STPOrganizationSettings', uselist=True, foreign_keys='[STPOrganizationSettings.ModifiedBy, STPOrganizationSettings.OrganizationId]', back_populates='STPUsersList1')
    STPUserLog: Mapped[List['STPUserLog']] = relationship('STPUserLog', uselist=True, foreign_keys='[STPUserLog.CreatedBy, STPUserLog.OrganizationId]', back_populates='STPUsersList_')
    STPUserLog_: Mapped[List['STPUserLog']] = relationship('STPUserLog', uselist=True, foreign_keys='[STPUserLog.ModifiedBy, STPUserLog.OrganizationId]', back_populates='STPUsersList1')
    STPUserLog1: Mapped[List['STPUserLog']] = relationship('STPUserLog', uselist=True, foreign_keys='[STPUserLog.UserId, STPUserLog.OrganizationId]', back_populates='STPUsersList2')
    STPUserProfilePics: Mapped[List['STPUserProfilePics']] = relationship('STPUserProfilePics', uselist=True, foreign_keys='[STPUserProfilePics.CreatedBy, STPUserProfilePics.OrganizationId]', back_populates='STPUsersList_')
    STPUserProfilePics_: Mapped[List['STPUserProfilePics']] = relationship('STPUserProfilePics', uselist=True, foreign_keys='[STPUserProfilePics.ModifiedBy, STPUserProfilePics.OrganizationId]', back_populates='STPUsersList1')
    STPUserProfilePics1: Mapped[List['STPUserProfilePics']] = relationship('STPUserProfilePics', uselist=True, foreign_keys='[STPUserProfilePics.UserId, STPUserProfilePics.OrganizationId]', back_populates='STPUsersList2')
    STPUserSettings: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, foreign_keys='[STPUserSettings.CreatedBy, STPUserSettings.OrganizationId]', back_populates='STPUsersList_')
    STPUserSettings_: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, foreign_keys='[STPUserSettings.ModifiedBy, STPUserSettings.OrganizationId]', back_populates='STPUsersList1')
    STPUserSettings1: Mapped[List['STPUserSettings']] = relationship('STPUserSettings', uselist=True, foreign_keys='[STPUserSettings.UserId, STPUserSettings.OrganizationId]', back_populates='STPUsersList2')
    SYSDeadLetter: Mapped[List['SYSDeadLetter']] = relationship('SYSDeadLetter', uselist=True, foreign_keys='[SYSDeadLetter.CreatedBy, SYSDeadLetter.OrganizationId]', back_populates='STPUsersList_')
    SYSDeadLetter_: Mapped[List['SYSDeadLetter']] = relationship('SYSDeadLetter', uselist=True, foreign_keys='[SYSDeadLetter.ModifiedBy, SYSDeadLetter.OrganizationId]', back_populates='STPUsersList1')
    DigiCommLimitProfileRule: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, foreign_keys='[DigiCommLimitProfileRule.CreatedBy, DigiCommLimitProfileRule.OrganizationId]', back_populates='STPUsersList_')
    DigiCommLimitProfileRule_: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, foreign_keys='[DigiCommLimitProfileRule.ModifiedBy, DigiCommLimitProfileRule.OrganizationId]', back_populates='STPUsersList1')
    STPNotificationLogs: Mapped[List['STPNotificationLogs']] = relationship('STPNotificationLogs', uselist=True, foreign_keys='[STPNotificationLogs.CreatedBy, STPNotificationLogs.OrganizationId]', back_populates='STPUsersList_')
    STPNotificationLogs_: Mapped[List['STPNotificationLogs']] = relationship('STPNotificationLogs', uselist=True, foreign_keys='[STPNotificationLogs.ModifiedBy, STPNotificationLogs.OrganizationId]', back_populates='STPUsersList1')
    STPOrgProviderConnectionSettingsLines: Mapped[List['STPOrgProviderConnectionSettingsLines']] = relationship('STPOrgProviderConnectionSettingsLines', uselist=True, foreign_keys='[STPOrgProviderConnectionSettingsLines.CreatedBy, STPOrgProviderConnectionSettingsLines.OrganizationId]', back_populates='STPUsersList_')
    STPOrgProviderConnectionSettingsLines_: Mapped[List['STPOrgProviderConnectionSettingsLines']] = relationship('STPOrgProviderConnectionSettingsLines', uselist=True, foreign_keys='[STPOrgProviderConnectionSettingsLines.ModifiedBy, STPOrgProviderConnectionSettingsLines.OrganizationId]', back_populates='STPUsersList1')


class SYSMessageLogs(Base):
    __tablename__ = 'SYSMessageLogs'
    __table_args__ = (
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='SYSMessageLogs_fk3'),
        PrimaryKeyConstraint('RecId', name='SYSMessageLogs_pk'),
        UniqueConstraint('LogId', name='SYSMessageLogs_LogId_key')
    )

    LogId = mapped_column(String(20), nullable=False, server_default=text("('LOG-'::text || (nextval('logid_seq'::regclass))::text)"))
    Status = mapped_column(String(100), nullable=False)
    EventType = mapped_column(String(100), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    MessageId = mapped_column(String(200), nullable=False)
    CampaignId = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Channel = mapped_column(String)

    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='SYSMessageLogs')


class SYSMessageMetrics(Base):
    __tablename__ = 'SYSMessageMetrics'
    __table_args__ = (
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='SYSMessageMetrics_fk3'),
        PrimaryKeyConstraint('RecId', name='SYSMessageMetrics_pk'),
        UniqueConstraint('MetricsId', name='SYSMessageMetrics_MetricsId_key')
    )

    MetricsId = mapped_column(String(20), nullable=False, server_default=text("('MID-'::text || (nextval('metricsid_seq'::regclass))::text)"))
    EventType = mapped_column(String(100), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    MessageId = mapped_column(String(200), nullable=False)
    CampaignId = mapped_column(String(20))
    Duration = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='SYSMessageMetrics')


class SYSMessageQueue(Base):
    __tablename__ = 'SYSMessageQueue'
    __table_args__ = (
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='SYSMessageQueue_fk2'),
        PrimaryKeyConstraint('RecId', name='SYSMessageQueue_pk'),
        UniqueConstraint('MessageId', name='SYSMessageQueue_MessageId_key')
    )

    MessageId = mapped_column(String(200), nullable=False, server_default=text("('MSG-'::text || (nextval('messageid_seq'::regclass))::text)"))
    ScheduledDateTime = mapped_column(DateTime, nullable=False)
    Status = mapped_column(String(100), nullable=False)
    TransactionType = mapped_column(String(100), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Payload = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Channel = mapped_column(String)
    DISMessageId = mapped_column(String)
    TransactionId = mapped_column(String)
    Provider = mapped_column(String)
    ContactId = mapped_column(Integer)

    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='SYSMessageQueue')


class DigiCommLimitOverride(Base):
    __tablename__ = 'DigiCommLimitOverride'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelId'], ['STPChannels.ChannelId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk1'),
        ForeignKeyConstraint(['ProfileId'], ['DigiCommLimitOverride.RecId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk0'),
        ForeignKeyConstraint(['ProviderId'], ['STPProvider.ProviderId'], onupdate='CASCADE', name='DigiCommLimitOverride_fk5'),
        PrimaryKeyConstraint('RecId', name='DigiCommLimitOverride_pk'),
        UniqueConstraint('DigiCommLimitOverrideId', name='DigiCommLimitOverride_uid')
    )

    DigiCommLimitOverrideId = mapped_column(String(20), nullable=False, server_default=text("('DLP-'::text || (nextval('digicommlimitoverride_id_seq'::regclass))::text)"))
    ProfileId = mapped_column(Integer, nullable=False)
    ChannelId = mapped_column(String(120), nullable=False)
    ScopeKey = mapped_column(Enum('Tenant', 'SenderId', 'Campaign', 'Workspace', 'App', name='digicommlimitscope'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ProviderId = mapped_column(String(120))
    ScopeId = mapped_column(String(120))
    PerSecond = mapped_column(Integer)
    PerMinute = mapped_column(Integer)
    PerHour = mapped_column(Integer)
    PerDay = mapped_column(Integer)
    PerMonth = mapped_column(Integer)
    EffectiveFrom = mapped_column(DateTime)
    EffectiveTo = mapped_column(DateTime)
    Reason = mapped_column(Text)
    ReferenceId = mapped_column(Text)
    PurchasedUnits = mapped_column(BigInteger)
    MaxConcurrent = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped['STPChannels'] = relationship('STPChannels', back_populates='DigiCommLimitOverride')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DigiCommLimitOverride')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DigiCommLimitOverride_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='DigiCommLimitOverride')
    # DigiCommLimitOverride: Mapped['DigiCommLimitOverride'] = relationship('DigiCommLimitOverride', remote_side=[RecId], back_populates='DigiCommLimitOverride_reverse')
    # DigiCommLimitOverride_reverse: Mapped[List['DigiCommLimitOverride']] = relationship('DigiCommLimitOverride', uselist=True, remote_side=[ProfileId], back_populates='DigiCommLimitOverride')
    STPProvider_: Mapped[Optional['STPProvider']] = relationship('STPProvider', back_populates='DigiCommLimitOverride')


class DigiCommLimitProfile(Base):
    __tablename__ = 'DigiCommLimitProfile'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfile_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfile_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfile_fk1'),
        PrimaryKeyConstraint('RecId', name='DigiCommLimitProfile_pk'),
        UniqueConstraint('DigiCommLimitProfileId', name='DigiCommLimitProfile_uid')
    )

    DigiCommLimitProfileId = mapped_column(String(20), nullable=False, server_default=text("('DLP-'::text || (nextval('digicommlimitprofile_id_seq'::regclass))::text)"))
    Category = mapped_column(Enum('Internal', 'Provider', name='categorytype'), nullable=False)
    Name = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DigiCommLimitProfile')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DigiCommLimitProfile_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='DigiCommLimitProfile')
    DigiCommLimitProfileRule: Mapped[List['DigiCommLimitProfileRule']] = relationship('DigiCommLimitProfileRule', uselist=True, back_populates='DigiCommLimitProfile_')


class DigiCommSenderIdentity(Base):
    __tablename__ = 'DigiCommSenderIdentity'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelId'], ['STPChannels.ChannelId'], onupdate='CASCADE', name='DigiCommSenderIdentity_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommSenderIdentity_fk5'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommSenderIdentity_fk6'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='DigiCommSenderIdentity_fk4'),
        ForeignKeyConstraint(['ProviderId'], ['STPProvider.ProviderId'], onupdate='CASCADE', name='DigiCommSenderIdentity_fk2'),
        PrimaryKeyConstraint('RecId', name='DigiCommSenderIdentity_pk'),
        UniqueConstraint('DigiCommSenderId', name='DigiCommSenderIdentity_uid')
    )

    DigiCommSenderId = mapped_column(String(20), nullable=False, server_default=text("('DIS-'::text || (nextval('digicommsenderid_id_seq'::regclass))::text)"))
    ChannelId = mapped_column(String(120), nullable=False)
    ProviderId = mapped_column(String(120), nullable=False)
    SenderType = mapped_column(Enum('Phonenumber', 'Bot', 'Workspace', 'App', 'Emaildomain', 'Longcode', 'Shortcode', name='sendertype'), nullable=False)
    SenderKey = mapped_column(String(120), nullable=False)
    MetaData = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DisplayName = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped['STPChannels'] = relationship('STPChannels', back_populates='DigiCommSenderIdentity')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DigiCommSenderIdentity')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DigiCommSenderIdentity_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='DigiCommSenderIdentity')
    STPProvider_: Mapped['STPProvider'] = relationship('STPProvider', back_populates='DigiCommSenderIdentity')


class STPNotifications(Base):
    __tablename__ = 'STPNotifications'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelRefRecId'], ['STPChannels.RecId'], onupdate='CASCADE', name='Notifications_fk3'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='Notifications_fk2'),
        PrimaryKeyConstraint('RecId', name='Notifications_pk')
    )

    NotificationsStatus = mapped_column(Enum('pending', 'processing', 'completed', 'failed', name='notificationstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    ChannelRefRecId = mapped_column(Integer)
    Payload = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped[Optional['STPChannels']] = relationship('STPChannels', back_populates='STPNotifications')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPNotifications')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPNotifications_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPNotifications')
    STPNotificationLogs: Mapped[List['STPNotificationLogs']] = relationship('STPNotificationLogs', uselist=True, back_populates='STPNotifications_')


class STPORGProviderConnectionDetails(Base):
    __tablename__ = 'STPORGProviderConnectionDetails'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPORGProviderConnectionDetails_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPORGProviderConnectionDetails_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPORGProviderConnectionDetails_fk3'),
        ForeignKeyConstraint(['ProviderId'], ['STPProvider.ProviderId'], onupdate='CASCADE', name='STPORGProviderConnectionDetails_fk0'),
        PrimaryKeyConstraint('RecId', name='STPORGProviderConnectionDetails_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    payloadData = mapped_column(JSON)
    WebHookURL = mapped_column(Text)
    CallbackURL = mapped_column(Text)
    WebHookSupport = mapped_column(Boolean)
    ProviderId = mapped_column(String(30))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    IsPrimary = mapped_column(Boolean, server_default=text('false'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPORGProviderConnectionDetails')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPORGProviderConnectionDetails_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPORGProviderConnectionDetails')
    STPProvider_: Mapped[Optional['STPProvider']] = relationship('STPProvider', back_populates='STPORGProviderConnectionDetails')


class STPOrgProviderConnectionSettingsHeader(Base):
    __tablename__ = 'STPOrgProviderConnectionSettingsHeader'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsHeader_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsHeader_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsHeader_fk4'),
        ForeignKeyConstraint(['ProviderConnectionSettingRefRecId'], ['STPProviderConnectionSettings.RecId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsHeader_fk0'),
        PrimaryKeyConstraint('RecId', name='OrgProviderConnectionSettingsHeader_pk')
    )

    ProviderConnectionSettingRefRecId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    IsPrimary = mapped_column(Boolean, server_default=text('false'))
    APIKey = mapped_column(Text)
    WebHookURL = mapped_column(Text)
    WebHookSupport = mapped_column(Boolean, server_default=text('false'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPOrgProviderConnectionSettingsHeader')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPOrgProviderConnectionSettingsHeader_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPOrgProviderConnectionSettingsHeader')
    STPProviderConnectionSettings_: Mapped['STPProviderConnectionSettings'] = relationship('STPProviderConnectionSettings', back_populates='STPOrgProviderConnectionSettingsHeader')
    STPOrgProviderConnectionSettingsLines: Mapped[List['STPOrgProviderConnectionSettingsLines']] = relationship('STPOrgProviderConnectionSettingsLines', uselist=True, back_populates='STPOrgProviderConnectionSettingsHeader_')


class STPOrgTemplates(Base):
    __tablename__ = 'STPOrgTemplates'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelRecId'], ['STPChannels.RecId'], onupdate='CASCADE', name='OrgTemplates_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgTemplates_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgTemplates_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='OrgTemplates_fk3'),
        ForeignKeyConstraint(['TemplateId'], ['STPTemplates.RecId'], onupdate='CASCADE', name='OrgTemplates_fk0'),
        PrimaryKeyConstraint('RecId', name='OrgTemplates_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    TemplateId = mapped_column(Integer)
    TemplateName = mapped_column(String(80))
    ChannelRecId = mapped_column(Integer)
    Subject = mapped_column(Text)
    Content = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped[Optional['STPChannels']] = relationship('STPChannels', back_populates='STPOrgTemplates')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPOrgTemplates')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPOrgTemplates_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPOrgTemplates')
    STPTemplates_: Mapped[Optional['STPTemplates']] = relationship('STPTemplates', back_populates='STPOrgTemplates')


class STPOrganizationProfile(Base):
    __tablename__ = 'STPOrganizationProfile'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationProfile_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationProfile_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='OrganizationProfile_fk2'),
        PrimaryKeyConstraint('RecId', name='OrganizationProfile_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    OrganizationProfileId = mapped_column(String(20), server_default=text("('OL'::text || (nextval('organizationprofile_id_seq'::regclass))::text)"))
    Logo = mapped_column(LargeBinary)
    ImageType = mapped_column(String(100))
    DarkLogo = mapped_column(LargeBinary)
    Favicon = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPOrganizationProfile')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPOrganizationProfile_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPOrganizationProfile')


class STPOrganizationSettings(Base):
    __tablename__ = 'STPOrganizationSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPOrganizationSettings_fk3'),
        ForeignKeyConstraint(['DefaultLanguageId'], ['STPGlobalLanguages.LanguageId'], onupdate='CASCADE', name='STPOrganizationSettings_fk4'),
        ForeignKeyConstraint(['DefaultTimeZone'], ['STPTimezones.TimezoneId'], onupdate='CASCADE', name='STPOrganizationSettings_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPOrganizationSettings_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPOrganizationSettings_fk1'),
        PrimaryKeyConstraint('RecId', name='STPOrganizationSettings_pk')
    )

    DefaultDateFormat = mapped_column(Enum('mm/dd/yyyy', 'dd/mm/yyyy', 'yyyy/mm/dd', 'mm-dd-yyyy', 'dd-mm-yyyy', 'yyyy-mm-dd', 'mm.dd.yyyy', 'dd.mm.yyyy', 'yyyy.mm.dd', 'MM/dd/yyyy', 'dd/MM/yyyy', 'yyyy/MM/dd', 'MM-dd-yyyy', 'dd-MM-yyyy', 'yyyy-MM-dd', 'MM.dd.yyyy', 'dd.MM.yyyy', 'yyyy.MM.dd', name='defaultdateformat'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DefaultLanguageId = mapped_column(String(20))
    ThemeDirection = mapped_column(Boolean)
    AllowDomains = mapped_column(String(500))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    DefaultTimeZone = mapped_column(String(90))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPOrganizationSettings')
    STPGlobalLanguages_: Mapped[Optional['STPGlobalLanguages']] = relationship('STPGlobalLanguages', back_populates='STPOrganizationSettings')
    STPTimezones_: Mapped[Optional['STPTimezones']] = relationship('STPTimezones', back_populates='STPOrganizationSettings')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPOrganizationSettings_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPOrganizationSettings')


class STPUserLog(Base):
    __tablename__ = 'STPUserLog'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserLog_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserLog_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPUserLog_fk3'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserLog_fk0'),
        PrimaryKeyConstraint('RecId', name='STPUserLog_pk'),
        Index('UserLog_UserId_index', 'LogId', 'OrganizationId', unique=True)
    )

    UserId = mapped_column(String(120), nullable=False)
    LoginDateTime = mapped_column(DateTime, nullable=False)
    TokenPurpose = mapped_column(Enum('Registration', 'PasswordReset', 'Login', name='tokenpurpose'), nullable=False)
    LoginType = mapped_column(Enum('System', 'User', name='logintype'), nullable=False)
    Email = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    LogId = mapped_column(String(20), server_default=text("('LI-'::text || (nextval('userlog_id_seq'::regclass))::text)"))
    JWTToken = mapped_column(Text)
    IPAddress = mapped_column(String(500))
    TokenExpiryDateTime = mapped_column(DateTime)
    EnableAndDisable = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPUserLog')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPUserLog_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPUserLog')
    STPUsersList2: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[UserId, OrganizationId], back_populates='STPUserLog1')


class STPUserProfilePics(Base):
    __tablename__ = 'STPUserProfilePics'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserProfilePics_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserProfilePics_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPUserProfilePics_fk3'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserProfilePics_fk0'),
        PrimaryKeyConstraint('RecId', name='STPUserProfilePics_pk'),
        Index('UserProfilePics_UserId_index', 'UserId', 'OrganizationId')
    )

    UserId = mapped_column(String(120), nullable=False)
    ProfilePicture = mapped_column(LargeBinary, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    SubOrganizationId = mapped_column(Integer)
    UserName = mapped_column(String(120))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPUserProfilePics')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPUserProfilePics_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPUserProfilePics')
    STPUsersList2: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[UserId, OrganizationId], back_populates='STPUserProfilePics1')


class STPUserSettings(Base):
    __tablename__ = 'STPUserSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserSettings_fk3'),
        ForeignKeyConstraint(['DefaultLanguageId'], ['STPGlobalLanguages.LanguageId'], onupdate='CASCADE', name='STPUserSettings_fk2'),
        ForeignKeyConstraint(['DefaultTimeZone'], ['STPTimezones.TimezoneId'], onupdate='CASCADE', name='STPUserSettings_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserSettings_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='STPUserSettings_fk5'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='STPUserSettings_fk0'),
        PrimaryKeyConstraint('RecId', name='STPUserSettings_pk'),
        Index('UserSetting_UserId_index', 'UserId', 'OrganizationId', unique=True)
    )

    UserId = mapped_column(String(120), nullable=False)
    DefaultTimeZoneValue = mapped_column(String(120), nullable=False)
    DefaultLanguageId = mapped_column(String(20), nullable=False)
    DefaultDateFormat = mapped_column(Enum('mm/dd/yyyy', 'dd/mm/yyyy', 'yyyy/mm/dd', 'mm-dd-yyyy', 'dd-mm-yyyy', 'yyyy-mm-dd', 'mm.dd.yyyy', 'dd.mm.yyyy', 'yyyy.mm.dd', 'MM/dd/yyyy', 'dd/MM/yyyy', 'yyyy/MM/dd', 'MM-dd-yyyy', 'dd-MM-yyyy', 'yyyy-MM-dd', 'MM.dd.yyyy', 'dd.MM.yyyy', 'yyyy.MM.dd', name='defaultdateformat'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DefaultTimeZone = mapped_column(String(90), nullable=False)
    ThemeDirection = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPUserSettings')
    STPGlobalLanguages_: Mapped['STPGlobalLanguages'] = relationship('STPGlobalLanguages', back_populates='STPUserSettings')
    STPTimezones_: Mapped['STPTimezones'] = relationship('STPTimezones', back_populates='STPUserSettings')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPUserSettings_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPUserSettings')
    STPUsersList2: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[UserId, OrganizationId], back_populates='STPUserSettings1')


class SYSDeadLetter(Base):
    __tablename__ = 'SYSDeadLetter'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='SYSDeadLetter_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='SYSDeadLetter_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='SYSDeadLetter_fk2'),
        PrimaryKeyConstraint('RecId', name='SYSDeadLetter_pk'),
        UniqueConstraint('DeadLetterId', name='SYSDeadLetter_DeadLetterId_key')
    )

    DeadLetterId = mapped_column(String(20), nullable=False, server_default=text("('DL-'::text || (nextval('deadletterid_seq'::regclass))::text)"))
    EventType = mapped_column(String(100), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    payload = mapped_column(String(200))
    CampaignId = mapped_column(String(20))
    FailureReason = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SYSDeadLetter')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SYSDeadLetter_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='SYSDeadLetter')


class DigiCommLimitProfileRule(Base):
    __tablename__ = 'DigiCommLimitProfileRule'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelId'], ['STPChannels.ChannelId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk1'),
        ForeignKeyConstraint(['ProfileId'], ['DigiCommLimitProfile.RecId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk0'),
        ForeignKeyConstraint(['ProviderId'], ['STPProvider.ProviderId'], onupdate='CASCADE', name='DigiCommLimitProfileRule_fk5'),
        PrimaryKeyConstraint('RecId', name='DigiCommLimitProfileRule_pk'),
        UniqueConstraint('DigiCommLimitProfileRuleId', name='DigiCommLimitProfileRule_uid')
    )

    DigiCommLimitProfileRuleId = mapped_column(String(20), nullable=False, server_default=text("('DLP-'::text || (nextval('digicommlimitprofilerule_id_seq'::regclass))::text)"))
    ProfileId = mapped_column(Integer, nullable=False)
    ChannelId = mapped_column(String(120), nullable=False)
    ScopeKey = mapped_column(Enum('Tenant', 'SenderId', 'Campaign', 'Workspace', 'App', name='digicommlimitscope'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ProviderId = mapped_column(String(120))
    ScopeId = mapped_column(String(120))
    PerSecond = mapped_column(Integer)
    PerMinute = mapped_column(Integer)
    PerHour = mapped_column(Integer)
    PerMonth = mapped_column(Integer)
    PeriodMultiplier = mapped_column(Integer)
    MaxConcurrent = mapped_column(Integer)
    Priority = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    PerDay = mapped_column(Integer)

    STPChannels_: Mapped['STPChannels'] = relationship('STPChannels', back_populates='DigiCommLimitProfileRule')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DigiCommLimitProfileRule')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DigiCommLimitProfileRule_')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='DigiCommLimitProfileRule')
    DigiCommLimitProfile_: Mapped['DigiCommLimitProfile'] = relationship('DigiCommLimitProfile', back_populates='DigiCommLimitProfileRule')
    STPProvider_: Mapped[Optional['STPProvider']] = relationship('STPProvider', back_populates='DigiCommLimitProfileRule')


class STPNotificationLogs(Base):
    __tablename__ = 'STPNotificationLogs'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelRefRecId'], ['STPChannels.RecId'], onupdate='CASCADE', name='Notifications_fk3'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk1'),
        ForeignKeyConstraint(['NotificationRefRecId'], ['STPNotifications.RecId'], onupdate='CASCADE', name='Notifications_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='Notifications_fk2'),
        PrimaryKeyConstraint('RecId', name='STPNotificationLogs_pk')
    )

    NotificationsLogsStatus = mapped_column(Enum('sent', 'delivered', 'failed', 'skipped', name='notificationlogstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    NotificationRefRecId = mapped_column(Integer)
    ChannelRefRecId = mapped_column(Integer)
    Payload = mapped_column(JSONB)
    Error = mapped_column(Text)
    SentAt = mapped_column(Text)
    DeliveredAt = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPChannels_: Mapped[Optional['STPChannels']] = relationship('STPChannels', back_populates='STPNotificationLogs')
    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPNotificationLogs')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPNotificationLogs_')
    STPNotifications_: Mapped[Optional['STPNotifications']] = relationship('STPNotifications', back_populates='STPNotificationLogs')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPNotificationLogs')


class STPOrgProviderConnectionSettingsLines(Base):
    __tablename__ = 'STPOrgProviderConnectionSettingsLines'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsLines_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['STPUsersList.UserId', 'STPUsersList.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsLines_fk2'),
        ForeignKeyConstraint(['OrgProviderConnectionSettingsHeaderRefRecId'], ['STPOrgProviderConnectionSettingsHeader.RecId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsLines_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['STPOrganization.OrganizationId'], onupdate='CASCADE', name='OrgProviderConnectionSettingsLines_fk4'),
        PrimaryKeyConstraint('RecId', name='OrgProviderConnectionSettingsLines_pk')
    )

    OrgProviderConnectionSettingsHeaderRefRecId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    Key = mapped_column(String(250))
    Value = mapped_column(Text)
    IsEncripted = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    STPUsersList_: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='STPOrgProviderConnectionSettingsLines')
    STPUsersList1: Mapped['STPUsersList'] = relationship('STPUsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='STPOrgProviderConnectionSettingsLines_')
    STPOrgProviderConnectionSettingsHeader_: Mapped['STPOrgProviderConnectionSettingsHeader'] = relationship('STPOrgProviderConnectionSettingsHeader', back_populates='STPOrgProviderConnectionSettingsLines')
    STPOrganization_: Mapped['STPOrganization'] = relationship('STPOrganization', back_populates='STPOrgProviderConnectionSettingsLines')
