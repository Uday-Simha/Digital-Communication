from typing import List, Optional

from sqlalchemy import BigInteger, Boolean, Column, Date, DateTime, Double, Enum, ForeignKeyConstraint, Index, Integer, JSON, LargeBinary, Numeric, PrimaryKeyConstraint, String, Text, Time, UniqueConstraint, Uuid, text
from sqlalchemy.dialects.postgresql import INTERVAL, JSONB
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship
from sqlalchemy.orm.base import Mapped

Base = declarative_base()


class CardTypes(Base):
    __tablename__ = 'CardTypes'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='CardTypes_pk'),
        UniqueConstraint('CardId', name='CardTypes_CardId_key')
    )

    CardId = mapped_column(String(20), nullable=False, server_default=text("('CI-'::text || (nextval('cardid_seq'::regclass))::text)"))
    Name = mapped_column(String(50), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    IconURL = mapped_column(LargeBinary)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    TemplateCardTypes: Mapped[List['TemplateCardTypes']] = relationship('TemplateCardTypes', uselist=True, back_populates='CardTypes_')


class FunctionalEntities(Base):
    __tablename__ = 'FunctionalEntities'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='FunctionalEntities_pk'),
        UniqueConstraint('FunctionalEntityId', name='FunctionalEntities_FunctionalEntityId_key'),
        UniqueConstraint('FunctionalEntityName', name='FunctionalEntities_FunctionalEntityName_key')
    )

    FunctionalEntityId = mapped_column(String(30), nullable=False, server_default=text("('FUNC-'::text || (nextval('functionalentityid_id_seq'::regclass))::text)"))
    FunctionalEntityName = mapped_column(String(30), nullable=False)
    LinkedTables = mapped_column(String(40), nullable=False)
    RecId = mapped_column(Integer)
    FunctionalEntityDescription = mapped_column(Text)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    RolePrivileges: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, foreign_keys='[RolePrivileges.FunctionalEntityId]', back_populates='FunctionalEntities_')
    RolePrivileges_: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, foreign_keys='[RolePrivileges.FunctionalEntityName]', back_populates='FunctionalEntities1')


class GlobalAIModels(Base):
    __tablename__ = 'GlobalAIModels'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='GlobalAIModels_pk'),
        UniqueConstraint('RecId', name='RecId_key')
    )

    ModelName = mapped_column(String(225), nullable=False)
    RecId = mapped_column(Integer)
    ModelId = mapped_column(String(20), server_default=text("('AIMO'::text || (nextval('aimodels_id_seq'::regclass))::text)"))
    IsActive = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    GlobalAIFeatureModel: Mapped[List['GlobalAIFeatureModel']] = relationship('GlobalAIFeatureModel', uselist=True, back_populates='GlobalAIModels_')
    GlobalAIFeatureFields: Mapped[List['GlobalAIFeatureFields']] = relationship('GlobalAIFeatureFields', uselist=True, back_populates='GlobalAIModels_')
    OrgAIModelConfig: Mapped[List['OrgAIModelConfig']] = relationship('OrgAIModelConfig', uselist=True, back_populates='GlobalAIModels_')


class GlobalCurrencies(Base):
    __tablename__ = 'GlobalCurrencies'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='CurrencyGlobal_pk'),
        UniqueConstraint('CurrencyCode', name='GlobalCurrencies_CurrencyCode_key'),
        UniqueConstraint('GlobalCurrencyId', name='GlobalCurrencies_GlobalCurrencyId_key')
    )

    GlobalCurrencyId = mapped_column(String(100), nullable=False)
    CurrencyCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    GlobalCurrencyName = mapped_column(String(80))
    CurrencySymbol = mapped_column(String(10))
    CurrencyFormat = mapped_column(String(30))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Organization: Mapped[List['Organization']] = relationship('Organization', uselist=True, back_populates='GlobalCurrencies_')
    Companies: Mapped[List['Companies']] = relationship('Companies', uselist=True, back_populates='GlobalCurrencies_')
    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, back_populates='GlobalCurrencies_')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, back_populates='GlobalCurrencies_')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, back_populates='GlobalCurrencies_')


class GlobalLanguages(Base):
    __tablename__ = 'GlobalLanguages'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='GlobalLanguages_pk'),
        UniqueConstraint('ISOCode', name='GlobalLanguages_ISOCode_key'),
        UniqueConstraint('LanguageId', name='GlobalLanguages_LanguageId_key'),
        UniqueConstraint('LanguageName', name='GlobalLanguages_LanguageName_key')
    )

    LanguageId = mapped_column(String(20), nullable=False)
    LanguageName = mapped_column(String(30), nullable=False)
    ISOCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Countries: Mapped[List['Countries']] = relationship('Countries', uselist=True, back_populates='GlobalLanguages_')
    Organization: Mapped[List['Organization']] = relationship('Organization', uselist=True, back_populates='GlobalLanguages_')
    CampaignSettings: Mapped[List['CampaignSettings']] = relationship('CampaignSettings', uselist=True, back_populates='GlobalLanguages_')
    Companies: Mapped[List['Companies']] = relationship('Companies', uselist=True, back_populates='GlobalLanguages_')
    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, back_populates='GlobalLanguages_')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, back_populates='GlobalLanguages_')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, back_populates='GlobalLanguages_')
    ContactPreferences: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, back_populates='GlobalLanguages_')
    Surveys: Mapped[List['Surveys']] = relationship('Surveys', uselist=True, back_populates='GlobalLanguages_')
    CustomFieldTranslations: Mapped[List['CustomFieldTranslations']] = relationship('CustomFieldTranslations', uselist=True, back_populates='GlobalLanguages_')
    DemographicFieldTranslations: Mapped[List['DemographicFieldTranslations']] = relationship('DemographicFieldTranslations', uselist=True, back_populates='GlobalLanguages_')


class Locale(Base):
    __tablename__ = 'Locale'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Locale_pk'),
        UniqueConstraint('Code', name='Locale_Code_key'),
        UniqueConstraint('Name', name='Locale_Name_key')
    )

    Name = mapped_column(String(80), nullable=False)
    Code = mapped_column(String(20), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(220))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, back_populates='Locale_')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, back_populates='Locale_')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, back_populates='Locale_')


class NotificationTypes(Base):
    __tablename__ = 'NotificationTypes'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='NotificationTypes_pk'),
        UniqueConstraint('NotificationTypeId', name='NotificationTypes_NotificationTypeId_key')
    )

    NotificationTypeId = mapped_column(String(20), nullable=False)
    TemplateArea = mapped_column(Enum('Campaigs', 'Automations', 'Contacts', 'KanbanNotification', 'KanbanTemplate', 'Board', name='templatearea'), nullable=False)
    RecId = mapped_column(Integer)
    CustomFieldentity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    Module = mapped_column(String(160))
    Description = mapped_column(String(300))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Notifications: Mapped[List['Notifications']] = relationship('Notifications', uselist=True, back_populates='NotificationTypes_')
    ABTesting: Mapped[List['ABTesting']] = relationship('ABTesting', uselist=True, back_populates='NotificationTypes_')
    OrgNotificationPreferences: Mapped[List['OrgNotificationPreferences']] = relationship('OrgNotificationPreferences', uselist=True, back_populates='NotificationTypes_')


class SocialMediaPlatforms(Base):
    __tablename__ = 'SocialMediaPlatforms'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='SocialMediaPlatforms_pk'),
    )

    Name = mapped_column(String(100), nullable=False)
    Code = mapped_column(String(50), nullable=False)
    RecId = mapped_column(Integer)
    SocialMediaType = mapped_column(Enum('SocialNetwork', 'Messaging', 'Forums', 'AdPlaces', 'EmailTemplate', name='socialmediatype'), nullable=False)
    IconUrl = mapped_column(Text)
    BaseUrl = mapped_column(String(255))
    Description = mapped_column(Text)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    ContactLinks: Mapped[List['ContactLinks']] = relationship('ContactLinks', uselist=True, back_populates='SocialMediaPlatforms_')
    OrganizationSocialLinks: Mapped[List['OrganizationSocialLinks']] = relationship('OrganizationSocialLinks', uselist=True, back_populates='SocialMediaPlatforms_')
    CompanySociallinks: Mapped[List['CompanySociallinks']] = relationship('CompanySociallinks', uselist=True, back_populates='SocialMediaPlatforms_')
    ContactChannelMapping: Mapped[List['ContactChannelMapping']] = relationship('ContactChannelMapping', uselist=True, back_populates='SocialMediaPlatforms_')


class TemplateAreas(Base):
    __tablename__ = 'TemplateAreas'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Areas_pk'),
        UniqueConstraint('AreaId', name='TemplateAreas_AreaId_key')
    )

    AreaId = mapped_column(String(20), nullable=False, server_default=text("('AI-'::text || (nextval('templateareas_id_seq'::regclass))::text)"))
    AreaName = mapped_column(String(250), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Icon = mapped_column(LargeBinary)

    GlobalStatus: Mapped[List['GlobalStatus']] = relationship('GlobalStatus', uselist=True, back_populates='TemplateAreas_')
    GlobalTagCategories: Mapped[List['GlobalTagCategories']] = relationship('GlobalTagCategories', uselist=True, back_populates='TemplateAreas_')
    TaskConfigFields: Mapped[List['TaskConfigFields']] = relationship('TaskConfigFields', uselist=True, back_populates='TemplateAreas_')
    TemplateCardTypes: Mapped[List['TemplateCardTypes']] = relationship('TemplateCardTypes', uselist=True, back_populates='TemplateAreas_')
    TemplateShelfs: Mapped[List['TemplateShelfs']] = relationship('TemplateShelfs', uselist=True, back_populates='TemplateAreas_')


class Timezones(Base):
    __tablename__ = 'Timezones'
    __table_args__ = (
        PrimaryKeyConstraint('RecId', name='Timezones_pk'),
        UniqueConstraint('TimezoneId', name='Timezones_TimezoneId_key')
    )

    TimezoneId = mapped_column(String(90), nullable=False)
    RecId = mapped_column(Integer)
    TimezoneName = mapped_column(String(90))
    TimezoneCode = mapped_column(String(120))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Countries: Mapped[List['Countries']] = relationship('Countries', uselist=True, back_populates='Timezones_')
    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, back_populates='Timezones_')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, back_populates='Timezones_')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, back_populates='Timezones_')
    WorkingTimeTemplateTable: Mapped[List['WorkingTimeTemplateTable']] = relationship('WorkingTimeTemplateTable', uselist=True, back_populates='Timezones_')
    ContactPreferences: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, back_populates='Timezones_')


class Post(Base):
    __tablename__ = 'post'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='post_pkey'),
    )

    title = mapped_column(String, nullable=False)
    text = mapped_column('text', String, nullable=False)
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
    user: Mapped[List['User']] = relationship('User', uselist=True, back_populates='tier')


class Tokenblacklist(Base):
    __tablename__ = 'tokenblacklist'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='tokenblacklist_pkey'),
        Index('ix_tokenblacklist_token', 'token', unique=True)
    )

    id = mapped_column(Integer)
    token = mapped_column(String, nullable=False)
    expires_at = mapped_column(DateTime, nullable=False)


class Countries(Base):
    __tablename__ = 'Countries'
    __table_args__ = (
        ForeignKeyConstraint(['DefaultLanguageId'], ['GlobalLanguages.LanguageId'], name='Countries_fk0'),
        ForeignKeyConstraint(['DefaultTimezoneId'], ['Timezones.TimezoneId'], name='Countries_fk1'),
        PrimaryKeyConstraint('RecId', name='Countries_pk'),
        UniqueConstraint('CountryCode', name='Countries_CountryCode_key'),
        UniqueConstraint('CountryId', name='Countries_CountryId_key'),
        UniqueConstraint('CountryName', name='Countries_CountryName_key')
    )

    CountryId = mapped_column(String(30), nullable=False)
    CountryName = mapped_column(String(60), nullable=False)
    CountryCode = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    DefaultLanguageId = mapped_column(String(20))
    DefaultTimezoneId = mapped_column(String(90))
    Capital = mapped_column(String(30))
    Region = mapped_column(String(50))
    FlagUrl = mapped_column(String(250))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    TimezoneValue = mapped_column(String(30))
    DefaultCurrencyId = mapped_column(String(30))

    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='Countries')
    Timezones_: Mapped[Optional['Timezones']] = relationship('Timezones', back_populates='Countries')
    Organization: Mapped[List['Organization']] = relationship('Organization', uselist=True, back_populates='Countries_')
    States: Mapped[List['States']] = relationship('States', uselist=True, back_populates='Countries_')
    UsersList: Mapped[List['UsersList']] = relationship('UsersList', uselist=True, back_populates='Countries_')
    OrganizationAddresses: Mapped[List['OrganizationAddresses']] = relationship('OrganizationAddresses', uselist=True, back_populates='Countries_')
    UserMangement: Mapped[List['UserMangement']] = relationship('UserMangement', uselist=True, back_populates='Countries_')
    CompanyAddress: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, back_populates='Countries_')
    ContactAddreses: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, back_populates='Countries_')


class GlobalAIFeatureModel(Base):
    __tablename__ = 'GlobalAIFeatureModel'
    __table_args__ = (
        ForeignKeyConstraint(['ModelId'], ['GlobalAIModels.RecId'], onupdate='CASCADE', name='GlobalAIFeatureModel_fk0'),
        PrimaryKeyConstraint('RecId', name='GlobalAIFeatureModel_pk')
    )

    RecId = mapped_column(Integer)
    FeatureModelId = mapped_column(String(20), server_default=text("('AIFE'::text || (nextval('aifeaturemodel_id_seq'::regclass))::text)"))
    FeatureName = mapped_column(String(255))
    FeatureLabel = mapped_column(String(255))
    FeatureType = mapped_column(Enum('Text', 'Image', 'Video', 'Audio', 'Embedding', name='featuretype'))
    IsActive = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ModelId = mapped_column(Integer)

    GlobalAIModels_: Mapped[Optional['GlobalAIModels']] = relationship('GlobalAIModels', back_populates='GlobalAIFeatureModel')
    GlobalAIFeatureFields: Mapped[List['GlobalAIFeatureFields']] = relationship('GlobalAIFeatureFields', uselist=True, back_populates='GlobalAIFeatureModel_')
    OrgAIModelConfig: Mapped[List['OrgAIModelConfig']] = relationship('OrgAIModelConfig', uselist=True, back_populates='GlobalAIFeatureModel_')


class GlobalStatus(Base):
    __tablename__ = 'GlobalStatus'
    __table_args__ = (
        ForeignKeyConstraint(['AreaId'], ['TemplateAreas.RecId'], onupdate='CASCADE', name='GlobalStatus_fk'),
        PrimaryKeyConstraint('RecId', name='GlobalStatus_pk'),
        UniqueConstraint('StatusId', name='GlobalStatus_StatusId_key')
    )

    StatusId = mapped_column(String(20), nullable=False, server_default=text("('GS-'::text || (nextval('gstatus_id_seq'::regclass))::text)"))
    StatusName = mapped_column(String(250), nullable=False)
    RecId = mapped_column(Integer)
    StatusDescription = mapped_column(String(300))
    PreviousSteps = mapped_column(Text)
    AreaId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ShelfName = mapped_column(String(150))
    IsDeletable = mapped_column(Boolean, server_default=text('false'))

    TemplateAreas_: Mapped[Optional['TemplateAreas']] = relationship('TemplateAreas', back_populates='GlobalStatus')


class GlobalTagCategories(Base):
    __tablename__ = 'GlobalTagCategories'
    __table_args__ = (
        ForeignKeyConstraint(['Area'], ['TemplateAreas.RecId'], onupdate='CASCADE', name='GlobalTagCategories_fk'),
        PrimaryKeyConstraint('RecId', name='GlobalTagCategories_pk'),
        UniqueConstraint('TagCategoryId', name='GlobalTagCategories_TagCategoryId_key')
    )

    TagCategoryId = mapped_column(String(20), nullable=False, server_default=text("('GTC-'::text || (nextval('gtagcategoryid_id_seq'::regclass))::text)"))
    Name = mapped_column(String(250), nullable=False)
    Area = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(500))
    IsActive = mapped_column(Boolean, server_default=text('true'))

    TemplateAreas_: Mapped['TemplateAreas'] = relationship('TemplateAreas', back_populates='GlobalTagCategories')
    GlobalTags: Mapped[List['GlobalTags']] = relationship('GlobalTags', uselist=True, back_populates='GlobalTagCategories_')


class TaskConfigFields(Base):
    __tablename__ = 'TaskConfigFields'
    __table_args__ = (
        ForeignKeyConstraint(['Area'], ['TemplateAreas.RecId'], onupdate='CASCADE', name='TaskConfigFields_fk0'),
        PrimaryKeyConstraint('RecId', name='TaskConfigFields_pk'),
        UniqueConstraint('TaskFieldId', name='TaskConfigFields_TaskFieldId_key')
    )

    TaskFieldId = mapped_column(String(20), nullable=False, server_default=text("('TFI-'::text || (nextval('taskfieldid_id_seq'::regclass))::text)"))
    FieldName = mapped_column(String(50), nullable=False)
    FieldType = mapped_column(Enum('Email', 'Date', 'Amount', 'Integer', 'Decimal', 'List', 'Url', 'Text', 'Date&Time', 'Percent', 'Checkbox', 'LongInteger', name='fieldtype'), nullable=False)
    FieldLinkageType = mapped_column(Enum('System', 'Custom', name='fieldlinkagetype'), nullable=False)
    RecId = mapped_column(Integer)
    Area = mapped_column(Integer)
    Description = mapped_column(String(300))
    FieldLabel = mapped_column(String(50))
    FieldLinkedTable = mapped_column(Text)
    FieldValues = mapped_column(Text)
    Tooltip = mapped_column(String(500))
    DefaultValue = mapped_column(String(60))
    ShowToolTip = mapped_column(Boolean, server_default=text('true'))
    FieldstoShow = mapped_column(Integer)
    AllowMultiSelect = mapped_column(Boolean)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    TemplateAreas_: Mapped[Optional['TemplateAreas']] = relationship('TemplateAreas', back_populates='TaskConfigFields')
    TemplateTaskFieldMappings: Mapped[List['TemplateTaskFieldMappings']] = relationship('TemplateTaskFieldMappings', uselist=True, back_populates='TaskConfigFields_')


class TemplateCardTypes(Base):
    __tablename__ = 'TemplateCardTypes'
    __table_args__ = (
        ForeignKeyConstraint(['Area'], ['TemplateAreas.RecId'], onupdate='CASCADE', name='TemplateCardTypes_fk1'),
        ForeignKeyConstraint(['CardId'], ['CardTypes.RecId'], onupdate='CASCADE', name='TemplateCardTypes_fk0'),
        PrimaryKeyConstraint('RecId', name='TemplateCardTypes_pk'),
        UniqueConstraint('CardMappingId', name='TemplateCardTypes_CardMappingId_key')
    )

    CardMappingId = mapped_column(String(90), nullable=False, server_default=text("('CMI-'::text || (nextval('cardmappingid_seq'::regclass))::text)"))
    CardId = mapped_column(Integer, nullable=False)
    Area = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    TemplateAreas_: Mapped['TemplateAreas'] = relationship('TemplateAreas', back_populates='TemplateCardTypes')
    CardTypes_: Mapped['CardTypes'] = relationship('CardTypes', back_populates='TemplateCardTypes')


class TemplateShelfs(Base):
    __tablename__ = 'TemplateShelfs'
    __table_args__ = (
        ForeignKeyConstraint(['Area'], ['TemplateAreas.RecId'], onupdate='CASCADE', name='TemplateShelfs_fk0'),
        PrimaryKeyConstraint('RecId', name='TemplateShelfs_pk'),
        UniqueConstraint('TemplateShelfId', name='TemplateShelfs_TemplateShelfId_key')
    )

    TemplateShelfId = mapped_column(String(20), nullable=False, server_default=text("('TSI-'::text || (nextval('templateshelfid_seq'::regclass))::text)"))
    ShelfName = mapped_column(String(250), nullable=False)
    Area = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    OrderIndex = mapped_column(Integer)
    Color = mapped_column(String(50))
    IsDefault = mapped_column(Boolean, server_default=text('true'))
    WIPLimit = mapped_column(Integer, server_default=text('0'))

    TemplateAreas_: Mapped['TemplateAreas'] = relationship('TemplateAreas', back_populates='TemplateShelfs')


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


class User(Base):
    __tablename__ = 'user'
    __table_args__ = (
        ForeignKeyConstraint(['tier_id'], ['tier.id'], name='user_tier_id_fkey'),
        PrimaryKeyConstraint('id', 'uuid', name='user_pkey')
    )

    name = mapped_column(String, nullable=False)
    username = mapped_column(String, nullable=False)
    email = mapped_column(String, nullable=False)
    id = mapped_column(Integer, nullable=False)
    profile_image_url = mapped_column(String, nullable=False)
    hashed_password = mapped_column(String, nullable=False)
    is_superuser = mapped_column(Boolean, nullable=False)
    created_at = mapped_column(DateTime, nullable=False)
    uuid = mapped_column(Uuid, nullable=False)
    is_deleted = mapped_column(Boolean, nullable=False)
    tier_id = mapped_column(Integer)
    updated_at = mapped_column(DateTime)
    deleted_at = mapped_column(DateTime)

    tier: Mapped[Optional['Tier']] = relationship('Tier', back_populates='user')


class GlobalAIFeatureFields(Base):
    __tablename__ = 'GlobalAIFeatureFields'
    __table_args__ = (
        ForeignKeyConstraint(['FeatureType'], ['GlobalAIFeatureModel.RecId'], onupdate='CASCADE', name='GlobalAIFeatureFields_fk1'),
        ForeignKeyConstraint(['ModelId'], ['GlobalAIModels.RecId'], onupdate='CASCADE', name='GlobalAIFeatureFields_fk0'),
        PrimaryKeyConstraint('RecId', name='GlobalAIFeatureFieldsl_pk')
    )

    RecId = mapped_column(Integer)
    FieldId = mapped_column(String(20), server_default=text("('AIFE'::text || (nextval('aifeaturefields_id_seq'::regclass))::text)"))
    FieldName = mapped_column(String(255))
    FieldLabel = mapped_column(String(255))
    FeatureType = mapped_column(Integer)
    IsActive = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ModelId = mapped_column(Integer)

    GlobalAIFeatureModel_: Mapped[Optional['GlobalAIFeatureModel']] = relationship('GlobalAIFeatureModel', back_populates='GlobalAIFeatureFields')
    GlobalAIModels_: Mapped[Optional['GlobalAIModels']] = relationship('GlobalAIModels', back_populates='GlobalAIFeatureFields')


class GlobalTags(Base):
    __tablename__ = 'GlobalTags'
    __table_args__ = (
        ForeignKeyConstraint(['TagCategoryId'], ['GlobalTagCategories.RecId'], onupdate='CASCADE', name='GloTags_fk'),
        PrimaryKeyConstraint('RecId', name='GloTags_pk'),
        UniqueConstraint('TagId', name='GlobalTags_TagId_key')
    )

    TagId = mapped_column(String(20), nullable=False, server_default=text("('TG-'::text || (nextval('tagid_id_seq'::regclass))::text)"))
    TagName = mapped_column(String(250), nullable=False)
    RecId = mapped_column(Integer)
    HexaCode = mapped_column(String(300))
    TagCategoryId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    GlobalTagCategories_: Mapped[Optional['GlobalTagCategories']] = relationship('GlobalTagCategories', back_populates='GlobalTags')


class Organization(Base):
    __tablename__ = 'Organization'
    __table_args__ = (
        ForeignKeyConstraint(['Currency'], ['GlobalCurrencies.CurrencyCode'], onupdate='CASCADE', name='Organization_fk2'),
        ForeignKeyConstraint(['HeadquartersCountry'], ['Countries.CountryCode'], onupdate='CASCADE', name='Organization_fk0'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='Organization_fk1'),
        PrimaryKeyConstraint('RecId', name='STPOrganization_pk'),
        UniqueConstraint('OrganizationId', name='Organization_OrganizationId_key')
    )

    Name = mapped_column(String(255), nullable=False)
    BusinessType = mapped_column(Enum('Customer', 'Partner', 'Reseller', 'Prospect', name='businesstype'), nullable=False)
    Status = mapped_column(Enum('Active', 'Inactive', 'Suspended', 'On hold', 'Cancelled', name='status'), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer, nullable=False)
    Description = mapped_column(Text)
    HeadquartersCountry = mapped_column(String(30))
    Currency = mapped_column(String(30))
    Language = mapped_column(String(90))
    Website = mapped_column(String(255))
    LogoUrl = mapped_column(String(255))
    Industry = mapped_column(Enum('InformationTechnology', 'HealthcareandPharmaceuticals', 'Manufacturing', 'ConstructionandInfrastructure', 'FinancialServices', 'RetailandE-Commerce', 'LogisticsAndSupplyChain', 'Education', 'GovernmentandPublicSector', 'HospitalityandTourism', 'EnergyandUtilities', 'ProfessionalServices', 'Others', 'None', name='industries'))
    Size = mapped_column(Enum('1-10', '11-50', '51-100', '101-250', '251-500', '500+', 'NULL', 'None', name='organizationsize'))
    OrganizationType = mapped_column(Enum('Business', 'Individual', name='organizationtype'))

    GlobalCurrencies_: Mapped[Optional['GlobalCurrencies']] = relationship('GlobalCurrencies', back_populates='Organization')
    Countries_: Mapped[Optional['Countries']] = relationship('Countries', back_populates='Organization')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='Organization')
    UsersList: Mapped[List['UsersList']] = relationship('UsersList', uselist=True, back_populates='Organization_')
    AIModelTasks: Mapped[List['AIModelTasks']] = relationship('AIModelTasks', uselist=True, back_populates='Organization_')
    AIModels: Mapped[List['AIModels']] = relationship('AIModels', uselist=True, back_populates='Organization_')
    Boards: Mapped[List['Boards']] = relationship('Boards', uselist=True, back_populates='Organization_')
    BrandKits: Mapped[List['BrandKits']] = relationship('BrandKits', uselist=True, back_populates='Organization_')
    CampaignGroup: Mapped[List['CampaignGroup']] = relationship('CampaignGroup', uselist=True, back_populates='Organization_')
    CampaignSettings: Mapped[List['CampaignSettings']] = relationship('CampaignSettings', uselist=True, back_populates='Organization_')
    ChannelProviderKeys: Mapped[List['ChannelProviderKeys']] = relationship('ChannelProviderKeys', uselist=True, back_populates='Organization_')
    ChannelThrottleLimits: Mapped[List['ChannelThrottleLimits']] = relationship('ChannelThrottleLimits', uselist=True, back_populates='Organization_')
    Channels: Mapped[List['Channels']] = relationship('Channels', uselist=True, back_populates='Organization_')
    ChatbotUsers: Mapped[List['ChatbotUsers']] = relationship('ChatbotUsers', uselist=True, back_populates='Organization_')
    Companies: Mapped[List['Companies']] = relationship('Companies', uselist=True, back_populates='Organization_')
    ContactGroup: Mapped[List['ContactGroup']] = relationship('ContactGroup', uselist=True, back_populates='Organization_')
    ContactLinks: Mapped[List['ContactLinks']] = relationship('ContactLinks', uselist=True, back_populates='Organization_')
    Contacts: Mapped[List['Contacts']] = relationship('Contacts', uselist=True, back_populates='Organization_')
    CustomeFieldGroup: Mapped[List['CustomeFieldGroup']] = relationship('CustomeFieldGroup', uselist=True, back_populates='Organization_')
    DataImportTaskLogs: Mapped[List['DataImportTaskLogs']] = relationship('DataImportTaskLogs', uselist=True, back_populates='Organization_')
    Departments: Mapped[List['Departments']] = relationship('Departments', uselist=True, back_populates='Organization_')
    EmailTemplate: Mapped[List['EmailTemplate']] = relationship('EmailTemplate', uselist=True, back_populates='Organization_')
    EmailTemplateMedia: Mapped[List['EmailTemplateMedia']] = relationship('EmailTemplateMedia', uselist=True, back_populates='Organization_')
    FieldGroup: Mapped[List['FieldGroup']] = relationship('FieldGroup', uselist=True, back_populates='Organization_')
    GoalSetup: Mapped[List['GoalSetup']] = relationship('GoalSetup', uselist=True, back_populates='Organization_')
    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, back_populates='Organization_')
    KnowledgeBaseDocuments: Mapped[List['KnowledgeBaseDocuments']] = relationship('KnowledgeBaseDocuments', uselist=True, back_populates='Organization_')
    MessageChannels: Mapped[List['MessageChannels']] = relationship('MessageChannels', uselist=True, back_populates='Organization_')
    MessagingChannelProviders: Mapped[List['MessagingChannelProviders']] = relationship('MessagingChannelProviders', uselist=True, back_populates='Organization_')
    MetricCatalog: Mapped[List['MetricCatalog']] = relationship('MetricCatalog', uselist=True, back_populates='Organization_')
    Notifications: Mapped[List['Notifications']] = relationship('Notifications', uselist=True, back_populates='Organization_')
    OrgAIModelConfig: Mapped[List['OrgAIModelConfig']] = relationship('OrgAIModelConfig', uselist=True, back_populates='Organization_')
    OrgCustomTemplate: Mapped[List['OrgCustomTemplate']] = relationship('OrgCustomTemplate', uselist=True, back_populates='Organization_')
    OrgDocs: Mapped[List['OrgDocs']] = relationship('OrgDocs', uselist=True, back_populates='Organization_')
    OrgDocumentFileTypes: Mapped[List['OrgDocumentFileTypes']] = relationship('OrgDocumentFileTypes', uselist=True, back_populates='Organization_')
    OrgTemplateStatus: Mapped[List['OrgTemplateStatus']] = relationship('OrgTemplateStatus', uselist=True, back_populates='Organization_')
    OrganizationAddresses: Mapped[List['OrganizationAddresses']] = relationship('OrganizationAddresses', uselist=True, back_populates='Organization_')
    OrganizationChannelProviderConfig: Mapped[List['OrganizationChannelProviderConfig']] = relationship('OrganizationChannelProviderConfig', uselist=True, back_populates='Organization_')
    OrganizationContacts: Mapped[List['OrganizationContacts']] = relationship('OrganizationContacts', uselist=True, back_populates='Organization_')
    OrganizationLogo: Mapped[List['OrganizationLogo']] = relationship('OrganizationLogo', uselist=True, back_populates='Organization_')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, back_populates='Organization_')
    OrganizationSocialLinks: Mapped[List['OrganizationSocialLinks']] = relationship('OrganizationSocialLinks', uselist=True, back_populates='Organization_')
    PeopleList: Mapped[List['PeopleList']] = relationship('PeopleList', uselist=True, back_populates='Organization_')
    Roles: Mapped[List['Roles']] = relationship('Roles', uselist=True, back_populates='Organization_')
    SegmentationGroup: Mapped[List['SegmentationGroup']] = relationship('SegmentationGroup', uselist=True, back_populates='Organization_')
    ShorternUrls: Mapped[List['ShorternUrls']] = relationship('ShorternUrls', uselist=True, back_populates='Organization_')
    StorageProviders: Mapped[List['StorageProviders']] = relationship('StorageProviders', uselist=True, back_populates='Organization_')
    StorageSettings: Mapped[List['StorageSettings']] = relationship('StorageSettings', uselist=True, back_populates='Organization_')
    SupportTickets: Mapped[List['SupportTickets']] = relationship('SupportTickets', uselist=True, back_populates='Organization_')
    SurveyCategories: Mapped[List['SurveyCategories']] = relationship('SurveyCategories', uselist=True, back_populates='Organization_')
    TagCategory: Mapped[List['TagCategory']] = relationship('TagCategory', uselist=True, back_populates='Organization_')
    Tags: Mapped[List['Tags']] = relationship('Tags', uselist=True, back_populates='Organization_')
    TemplateShelfsOrg: Mapped[List['TemplateShelfsOrg']] = relationship('TemplateShelfsOrg', uselist=True, back_populates='Organization_')
    TemplateTaskFieldMappings: Mapped[List['TemplateTaskFieldMappings']] = relationship('TemplateTaskFieldMappings', uselist=True, back_populates='Organization_')
    UserGroups: Mapped[List['UserGroups']] = relationship('UserGroups', uselist=True, back_populates='Organization_')
    UserMangement: Mapped[List['UserMangement']] = relationship('UserMangement', uselist=True, back_populates='Organization_')
    UserProfilePics: Mapped[List['UserProfilePics']] = relationship('UserProfilePics', uselist=True, back_populates='Organization_')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, back_populates='Organization_')
    WorkflowTemplateTable: Mapped[List['WorkflowTemplateTable']] = relationship('WorkflowTemplateTable', uselist=True, back_populates='Organization_')
    WorkingTimeTemplateTable: Mapped[List['WorkingTimeTemplateTable']] = relationship('WorkingTimeTemplateTable', uselist=True, back_populates='Organization_')
    ABTesting: Mapped[List['ABTesting']] = relationship('ABTesting', uselist=True, back_populates='Organization_')
    AIModelPricing: Mapped[List['AIModelPricing']] = relationship('AIModelPricing', uselist=True, back_populates='Organization_')
    AIModelUsageLogs: Mapped[List['AIModelUsageLogs']] = relationship('AIModelUsageLogs', uselist=True, back_populates='Organization_')
    Associations: Mapped[List['Associations']] = relationship('Associations', uselist=True, back_populates='Organization_')
    BoardCardTypes: Mapped[List['BoardCardTypes']] = relationship('BoardCardTypes', uselist=True, back_populates='Organization_')
    BoardMembers: Mapped[List['BoardMembers']] = relationship('BoardMembers', uselist=True, back_populates='Organization_')
    BoardSettings: Mapped[List['BoardSettings']] = relationship('BoardSettings', uselist=True, back_populates='Organization_')
    BrandKitFavicons: Mapped[List['BrandKitFavicons']] = relationship('BrandKitFavicons', uselist=True, back_populates='Organization_')
    BrandKitLogos: Mapped[List['BrandKitLogos']] = relationship('BrandKitLogos', uselist=True, back_populates='Organization_')
    BrandkitColors: Mapped[List['BrandkitColors']] = relationship('BrandkitColors', uselist=True, back_populates='Organization_')
    BrandkitFonts: Mapped[List['BrandkitFonts']] = relationship('BrandkitFonts', uselist=True, back_populates='Organization_')
    BrandkitReferences: Mapped[List['BrandkitReferences']] = relationship('BrandkitReferences', uselist=True, back_populates='Organization_')
    BrandproductServices: Mapped[List['BrandproductServices']] = relationship('BrandproductServices', uselist=True, back_populates='Organization_')
    Campaigns: Mapped[List['Campaigns']] = relationship('Campaigns', uselist=True, back_populates='Organization_')
    CompaniesProductServices: Mapped[List['CompaniesProductServices']] = relationship('CompaniesProductServices', uselist=True, back_populates='Organization_')
    CompanyAddress: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, back_populates='Organization_')
    CompanyContacts: Mapped[List['CompanyContacts']] = relationship('CompanyContacts', uselist=True, back_populates='Organization_')
    CompanySociallinks: Mapped[List['CompanySociallinks']] = relationship('CompanySociallinks', uselist=True, back_populates='Organization_')
    ContactAddreses: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, back_populates='Organization_')
    ContactBusinessCard: Mapped[List['ContactBusinessCard']] = relationship('ContactBusinessCard', uselist=True, back_populates='Organization_')
    ContactChannelMapping: Mapped[List['ContactChannelMapping']] = relationship('ContactChannelMapping', uselist=True, back_populates='Organization_')
    ContactNotes: Mapped[List['ContactNotes']] = relationship('ContactNotes', uselist=True, back_populates='Organization_')
    ContactPreferences: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, back_populates='Organization_')
    ContactProfilePicture: Mapped[List['ContactProfilePicture']] = relationship('ContactProfilePicture', uselist=True, back_populates='Organization_')
    CustomFields: Mapped[List['CustomFields']] = relationship('CustomFields', uselist=True, back_populates='Organization_')
    DataImportErrorLogs: Mapped[List['DataImportErrorLogs']] = relationship('DataImportErrorLogs', uselist=True, back_populates='Organization_')
    Demographic: Mapped[List['Demographic']] = relationship('Demographic', uselist=True, back_populates='Organization_')
    OrgChannelProviderLogs: Mapped[List['OrgChannelProviderLogs']] = relationship('OrgChannelProviderLogs', uselist=True, back_populates='Organization_')
    OrgKnowledgeBaseEntries: Mapped[List['OrgKnowledgeBaseEntries']] = relationship('OrgKnowledgeBaseEntries', uselist=True, back_populates='Organization_')
    OrgNotificationPreferences: Mapped[List['OrgNotificationPreferences']] = relationship('OrgNotificationPreferences', uselist=True, back_populates='Organization_')
    PeopleListValue: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, back_populates='Organization_')
    RolePrivileges: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, back_populates='Organization_')
    Shelfs: Mapped[List['Shelfs']] = relationship('Shelfs', uselist=True, back_populates='Organization_')
    Status_: Mapped[List['Status']] = relationship('Status', uselist=True, back_populates='Organization_')
    Surveys: Mapped[List['Surveys']] = relationship('Surveys', uselist=True, back_populates='Organization_')
    UserGroupMappings: Mapped[List['UserGroupMappings']] = relationship('UserGroupMappings', uselist=True, back_populates='Organization_')
    UserRemainders: Mapped[List['UserRemainders']] = relationship('UserRemainders', uselist=True, back_populates='Organization_')
    UserRoleMappings: Mapped[List['UserRoleMappings']] = relationship('UserRoleMappings', uselist=True, back_populates='Organization_')
    WorkFlowTrackingTable: Mapped[List['WorkFlowTrackingTable']] = relationship('WorkFlowTrackingTable', uselist=True, back_populates='Organization_')
    WorkflowTemplateLines: Mapped[List['WorkflowTemplateLines']] = relationship('WorkflowTemplateLines', uselist=True, back_populates='Organization_')
    WorkingTimeTemplateLines: Mapped[List['WorkingTimeTemplateLines']] = relationship('WorkingTimeTemplateLines', uselist=True, back_populates='Organization_')
    AssociationsFieldConfigurations: Mapped[List['AssociationsFieldConfigurations']] = relationship('AssociationsFieldConfigurations', uselist=True, back_populates='Organization_')
    BroadcastLog: Mapped[List['BroadcastLog']] = relationship('BroadcastLog', uselist=True, back_populates='Organization_')
    CampaignAssets: Mapped[List['CampaignAssets']] = relationship('CampaignAssets', uselist=True, back_populates='Organization_')
    CampaignAudiences: Mapped[List['CampaignAudiences']] = relationship('CampaignAudiences', uselist=True, back_populates='Organization_')
    CampaignChannels: Mapped[List['CampaignChannels']] = relationship('CampaignChannels', uselist=True, back_populates='Organization_')
    CampaignEvents: Mapped[List['CampaignEvents']] = relationship('CampaignEvents', uselist=True, back_populates='Organization_')
    CampaignGoals: Mapped[List['CampaignGoals']] = relationship('CampaignGoals', uselist=True, back_populates='Organization_')
    CampaignKnowledgeBase: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, back_populates='Organization_')
    CampaignSchedules: Mapped[List['CampaignSchedules']] = relationship('CampaignSchedules', uselist=True, back_populates='Organization_')
    CampaignVariants: Mapped[List['CampaignVariants']] = relationship('CampaignVariants', uselist=True, back_populates='Organization_')
    ContactFieldConfigurations: Mapped[List['ContactFieldConfigurations']] = relationship('ContactFieldConfigurations', uselist=True, back_populates='Organization_')
    CustomFieldListValues: Mapped[List['CustomFieldListValues']] = relationship('CustomFieldListValues', uselist=True, back_populates='Organization_')
    CustomFieldTranslations: Mapped[List['CustomFieldTranslations']] = relationship('CustomFieldTranslations', uselist=True, back_populates='Organization_')
    CustomFieldValues: Mapped[List['CustomFieldValues']] = relationship('CustomFieldValues', uselist=True, back_populates='Organization_')
    DemographicFieldListValues: Mapped[List['DemographicFieldListValues']] = relationship('DemographicFieldListValues', uselist=True, back_populates='Organization_')
    DemographicFieldTranslations: Mapped[List['DemographicFieldTranslations']] = relationship('DemographicFieldTranslations', uselist=True, back_populates='Organization_')
    DemographicFieldValues: Mapped[List['DemographicFieldValues']] = relationship('DemographicFieldValues', uselist=True, back_populates='Organization_')
    MessageQueue: Mapped[List['MessageQueue']] = relationship('MessageQueue', uselist=True, back_populates='Organization_')
    StatusSettings: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, back_populates='Organization_')
    Suppressions: Mapped[List['Suppressions']] = relationship('Suppressions', uselist=True, back_populates='Organization_')
    SurveyDesignVersions: Mapped[List['SurveyDesignVersions']] = relationship('SurveyDesignVersions', uselist=True, back_populates='Organization_')
    SurveyResponses: Mapped[List['SurveyResponses']] = relationship('SurveyResponses', uselist=True, back_populates='Organization_')
    SurveyStats: Mapped[List['SurveyStats']] = relationship('SurveyStats', uselist=True, back_populates='Organization_')
    Tasks: Mapped[List['Tasks']] = relationship('Tasks', uselist=True, back_populates='Organization_')
    WorkFlowTrackingWorkItems: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, back_populates='Organization_')
    CampaignAKnowledgeBaseDocs: Mapped[List['CampaignAKnowledgeBaseDocs']] = relationship('CampaignAKnowledgeBaseDocs', uselist=True, back_populates='Organization_')
    CampaignChannelMessages: Mapped[List['CampaignChannelMessages']] = relationship('CampaignChannelMessages', uselist=True, back_populates='Organization_')
    CampaignTargets: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, back_populates='Organization_')
    CheckLists: Mapped[List['CheckLists']] = relationship('CheckLists', uselist=True, back_populates='Organization_')
    Comments: Mapped[List['Comments']] = relationship('Comments', uselist=True, back_populates='Organization_')
    TaskDocuments: Mapped[List['TaskDocuments']] = relationship('TaskDocuments', uselist=True, back_populates='Organization_')
    TaskLogs: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, back_populates='Organization_')
    WorkflowTrackingHistory: Mapped[List['WorkflowTrackingHistory']] = relationship('WorkflowTrackingHistory', uselist=True, back_populates='Organization_')


class States(Base):
    __tablename__ = 'States'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='States_fk0'),
        PrimaryKeyConstraint('RecId', name='States_pk'),
        Index('States_Id_index', 'StateId', 'Country', unique=True)
    )

    StateId = mapped_column(String(90), nullable=False)
    StateName = mapped_column(String(90), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    RecId = mapped_column(Integer)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Countries_: Mapped['Countries'] = relationship('Countries', back_populates='States')
    UsersList: Mapped[List['UsersList']] = relationship('UsersList', uselist=True, back_populates='States_')
    OrganizationAddresses: Mapped[List['OrganizationAddresses']] = relationship('OrganizationAddresses', uselist=True, back_populates='States_')
    UserMangement: Mapped[List['UserMangement']] = relationship('UserMangement', uselist=True, back_populates='States_')
    CompanyAddress: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, back_populates='States_')
    ContactAddreses: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, back_populates='States_')


class UsersList(Base):
    __tablename__ = 'UsersList'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='UsersList_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UsersList_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UsersList_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UsersList_fk4'),
        ForeignKeyConstraint(['State', 'Country'], ['States.StateId', 'States.Country'], onupdate='CASCADE', name='UsersList_fk0'),
        PrimaryKeyConstraint('RecId', name='UsersList_pk'),
        Index('Users_UserId_index', 'UserId', 'OrganizationId', unique=True)
    )

    UserId = mapped_column(String(120), nullable=False)
    FirstName = mapped_column(String(250), nullable=False)
    LastName = mapped_column(String(250), nullable=False)
    PasswordHash = mapped_column(String(250), nullable=False)
    Email = mapped_column(String(120), nullable=False)
    UserStatus = mapped_column(Enum('Created', 'SentInvitation', 'ResentInvitation', 'Registered', 'PasswordReset', 'PutOnHold', 'DisableUser', name='userstatus'), nullable=False)
    TourStatus = mapped_column(Enum('Active', 'Completed', 'Requested', name='tourstatus'), nullable=False)
    Country = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    State = mapped_column(String(90))
    City = mapped_column(String(90))
    SessionId = mapped_column(String(100))
    IsSuperAdmin = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    SetUpWidgets = mapped_column(Boolean)
    Gender = mapped_column(Enum('Male', 'Female', 'Others', 'NotSpecified ', name='gender'))
    DateOfBirth = mapped_column(DateTime)

    Countries_: Mapped['Countries'] = relationship('Countries', back_populates='UsersList')
    # UsersList: Mapped['UsersList'] = relationship('UsersList', remote_side=[RecId], foreign_keys=[CreatedBy, OrganizationId], back_populates='UsersList_reverse')
    # UsersList_reverse: Mapped[List['UsersList']] = relationship('UsersList', uselist=True, remote_side=[CreatedBy, OrganizationId], foreign_keys=[CreatedBy, OrganizationId], back_populates='UsersList')
    # UsersList_: Mapped['UsersList'] = relationship('UsersList', remote_side=[RecId], foreign_keys=[ModifiedBy, OrganizationId], back_populates='UsersList__reverse')
    # UsersList__reverse: Mapped[List['UsersList']] = relationship('UsersList', uselist=True, remote_side=[ModifiedBy, OrganizationId], foreign_keys=[ModifiedBy, OrganizationId], back_populates='UsersList_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UsersList')
    States_: Mapped[Optional['States']] = relationship('States', back_populates='UsersList')
    AIModelTasks: Mapped[List['AIModelTasks']] = relationship('AIModelTasks', uselist=True, foreign_keys='[AIModelTasks.CreatedBy, AIModelTasks.OrganizationId]', back_populates='UsersList_')
    AIModelTasks_: Mapped[List['AIModelTasks']] = relationship('AIModelTasks', uselist=True, foreign_keys='[AIModelTasks.ModifiedBy, AIModelTasks.OrganizationId]', back_populates='UsersList1')
    AIModels: Mapped[List['AIModels']] = relationship('AIModels', uselist=True, foreign_keys='[AIModels.CreatedBy, AIModels.OrganizationId]', back_populates='UsersList_')
    AIModels_: Mapped[List['AIModels']] = relationship('AIModels', uselist=True, foreign_keys='[AIModels.ModifiedBy, AIModels.OrganizationId]', back_populates='UsersList1')
    Boards: Mapped[List['Boards']] = relationship('Boards', uselist=True, foreign_keys='[Boards.CreatedBy, Boards.OrganizationId]', back_populates='UsersList_')
    Boards_: Mapped[List['Boards']] = relationship('Boards', uselist=True, foreign_keys='[Boards.ModifiedBy, Boards.OrganizationId]', back_populates='UsersList1')
    BrandKits: Mapped[List['BrandKits']] = relationship('BrandKits', uselist=True, foreign_keys='[BrandKits.CreatedBy, BrandKits.OrganizationId]', back_populates='UsersList_')
    BrandKits_: Mapped[List['BrandKits']] = relationship('BrandKits', uselist=True, foreign_keys='[BrandKits.ModifiedBy, BrandKits.OrganizationId]', back_populates='UsersList1')
    CampaignGroup: Mapped[List['CampaignGroup']] = relationship('CampaignGroup', uselist=True, foreign_keys='[CampaignGroup.CreatedBy, CampaignGroup.OrganizationId]', back_populates='UsersList_')
    CampaignGroup_: Mapped[List['CampaignGroup']] = relationship('CampaignGroup', uselist=True, foreign_keys='[CampaignGroup.ModifiedBy, CampaignGroup.OrganizationId]', back_populates='UsersList1')
    CampaignSettings: Mapped[List['CampaignSettings']] = relationship('CampaignSettings', uselist=True, foreign_keys='[CampaignSettings.CreatedBy, CampaignSettings.OrganizationId]', back_populates='UsersList_')
    CampaignSettings_: Mapped[List['CampaignSettings']] = relationship('CampaignSettings', uselist=True, foreign_keys='[CampaignSettings.ModifiedBy, CampaignSettings.OrganizationId]', back_populates='UsersList1')
    ChannelProviderKeys: Mapped[List['ChannelProviderKeys']] = relationship('ChannelProviderKeys', uselist=True, foreign_keys='[ChannelProviderKeys.CreatedBy, ChannelProviderKeys.OrganizationId]', back_populates='UsersList_')
    ChannelProviderKeys_: Mapped[List['ChannelProviderKeys']] = relationship('ChannelProviderKeys', uselist=True, foreign_keys='[ChannelProviderKeys.ModifiedBy, ChannelProviderKeys.OrganizationId]', back_populates='UsersList1')
    ChannelThrottleLimits: Mapped[List['ChannelThrottleLimits']] = relationship('ChannelThrottleLimits', uselist=True, foreign_keys='[ChannelThrottleLimits.CreatedBy, ChannelThrottleLimits.OrganizationId]', back_populates='UsersList_')
    ChannelThrottleLimits_: Mapped[List['ChannelThrottleLimits']] = relationship('ChannelThrottleLimits', uselist=True, foreign_keys='[ChannelThrottleLimits.ModifiedBy, ChannelThrottleLimits.OrganizationId]', back_populates='UsersList1')
    Channels: Mapped[List['Channels']] = relationship('Channels', uselist=True, foreign_keys='[Channels.CreatedBy, Channels.OrganizationId]', back_populates='UsersList_')
    Channels_: Mapped[List['Channels']] = relationship('Channels', uselist=True, foreign_keys='[Channels.ModifiedBy, Channels.OrganizationId]', back_populates='UsersList1')
    ChatbotUsers: Mapped[List['ChatbotUsers']] = relationship('ChatbotUsers', uselist=True, foreign_keys='[ChatbotUsers.CreatedBy, ChatbotUsers.OrganizationId]', back_populates='UsersList_')
    ChatbotUsers_: Mapped[List['ChatbotUsers']] = relationship('ChatbotUsers', uselist=True, foreign_keys='[ChatbotUsers.ModifiedBy, ChatbotUsers.OrganizationId]', back_populates='UsersList1')
    Companies: Mapped[List['Companies']] = relationship('Companies', uselist=True, foreign_keys='[Companies.CreatedBy, Companies.OrganizationId]', back_populates='UsersList_')
    Companies_: Mapped[List['Companies']] = relationship('Companies', uselist=True, foreign_keys='[Companies.ModifiedBy, Companies.OrganizationId]', back_populates='UsersList1')
    ContactGroup: Mapped[List['ContactGroup']] = relationship('ContactGroup', uselist=True, foreign_keys='[ContactGroup.CreatedBy, ContactGroup.OrganizationId]', back_populates='UsersList_')
    ContactGroup_: Mapped[List['ContactGroup']] = relationship('ContactGroup', uselist=True, foreign_keys='[ContactGroup.ModifiedBy, ContactGroup.OrganizationId]', back_populates='UsersList1')
    ContactLinks: Mapped[List['ContactLinks']] = relationship('ContactLinks', uselist=True, foreign_keys='[ContactLinks.CreatedBy, ContactLinks.OrganizationId]', back_populates='UsersList_')
    ContactLinks_: Mapped[List['ContactLinks']] = relationship('ContactLinks', uselist=True, foreign_keys='[ContactLinks.ModifiedBy, ContactLinks.OrganizationId]', back_populates='UsersList1')
    Contacts: Mapped[List['Contacts']] = relationship('Contacts', uselist=True, foreign_keys='[Contacts.CreatedBy, Contacts.OrganizationId]', back_populates='UsersList_')
    Contacts_: Mapped[List['Contacts']] = relationship('Contacts', uselist=True, foreign_keys='[Contacts.ModifiedBy, Contacts.OrganizationId]', back_populates='UsersList1')
    CustomeFieldGroup: Mapped[List['CustomeFieldGroup']] = relationship('CustomeFieldGroup', uselist=True, foreign_keys='[CustomeFieldGroup.CreatedBy, CustomeFieldGroup.OrganizationId]', back_populates='UsersList_')
    CustomeFieldGroup_: Mapped[List['CustomeFieldGroup']] = relationship('CustomeFieldGroup', uselist=True, foreign_keys='[CustomeFieldGroup.ModifiedBy, CustomeFieldGroup.OrganizationId]', back_populates='UsersList1')
    DataImportTaskLogs: Mapped[List['DataImportTaskLogs']] = relationship('DataImportTaskLogs', uselist=True, foreign_keys='[DataImportTaskLogs.CreatedBy, DataImportTaskLogs.OrganizationId]', back_populates='UsersList_')
    DataImportTaskLogs_: Mapped[List['DataImportTaskLogs']] = relationship('DataImportTaskLogs', uselist=True, foreign_keys='[DataImportTaskLogs.ModifiedBy, DataImportTaskLogs.OrganizationId]', back_populates='UsersList1')
    Departments: Mapped[List['Departments']] = relationship('Departments', uselist=True, foreign_keys='[Departments.CreatedBy, Departments.OrganizationId]', back_populates='UsersList_')
    Departments_: Mapped[List['Departments']] = relationship('Departments', uselist=True, foreign_keys='[Departments.HeadUserId, Departments.OrganizationId]', back_populates='UsersList1')
    Departments1: Mapped[List['Departments']] = relationship('Departments', uselist=True, foreign_keys='[Departments.ModifiedBy, Departments.OrganizationId]', back_populates='UsersList2')
    EmailTemplate: Mapped[List['EmailTemplate']] = relationship('EmailTemplate', uselist=True, foreign_keys='[EmailTemplate.CreatedBy, EmailTemplate.OrganizationId]', back_populates='UsersList_')
    EmailTemplate_: Mapped[List['EmailTemplate']] = relationship('EmailTemplate', uselist=True, foreign_keys='[EmailTemplate.ModifiedBy, EmailTemplate.OrganizationId]', back_populates='UsersList1')
    EmailTemplateMedia: Mapped[List['EmailTemplateMedia']] = relationship('EmailTemplateMedia', uselist=True, foreign_keys='[EmailTemplateMedia.CreatedBy, EmailTemplateMedia.OrganizationId]', back_populates='UsersList_')
    EmailTemplateMedia_: Mapped[List['EmailTemplateMedia']] = relationship('EmailTemplateMedia', uselist=True, foreign_keys='[EmailTemplateMedia.ModifiedBy, EmailTemplateMedia.OrganizationId]', back_populates='UsersList1')
    FieldGroup: Mapped[List['FieldGroup']] = relationship('FieldGroup', uselist=True, foreign_keys='[FieldGroup.CreatedBy, FieldGroup.OrganizationId]', back_populates='UsersList_')
    FieldGroup_: Mapped[List['FieldGroup']] = relationship('FieldGroup', uselist=True, foreign_keys='[FieldGroup.ModifiedBy, FieldGroup.OrganizationId]', back_populates='UsersList1')
    GoalSetup: Mapped[List['GoalSetup']] = relationship('GoalSetup', uselist=True, foreign_keys='[GoalSetup.CreatedBy, GoalSetup.OrganizationId]', back_populates='UsersList_')
    GoalSetup_: Mapped[List['GoalSetup']] = relationship('GoalSetup', uselist=True, foreign_keys='[GoalSetup.ModifiedBy, GoalSetup.OrganizationId]', back_populates='UsersList1')
    KanbanSettings: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, foreign_keys='[KanbanSettings.CreatedBy, KanbanSettings.OrganizationId]', back_populates='UsersList_')
    KanbanSettings_: Mapped[List['KanbanSettings']] = relationship('KanbanSettings', uselist=True, foreign_keys='[KanbanSettings.ModifiedBy, KanbanSettings.OrganizationId]', back_populates='UsersList1')
    KnowledgeBaseDocuments: Mapped[List['KnowledgeBaseDocuments']] = relationship('KnowledgeBaseDocuments', uselist=True, foreign_keys='[KnowledgeBaseDocuments.CreatedBy, KnowledgeBaseDocuments.OrganizationId]', back_populates='UsersList_')
    KnowledgeBaseDocuments_: Mapped[List['KnowledgeBaseDocuments']] = relationship('KnowledgeBaseDocuments', uselist=True, foreign_keys='[KnowledgeBaseDocuments.ModifiedBy, KnowledgeBaseDocuments.OrganizationId]', back_populates='UsersList1')
    MessageChannels: Mapped[List['MessageChannels']] = relationship('MessageChannels', uselist=True, foreign_keys='[MessageChannels.CreatedBy, MessageChannels.OrganizationId]', back_populates='UsersList_')
    MessageChannels_: Mapped[List['MessageChannels']] = relationship('MessageChannels', uselist=True, foreign_keys='[MessageChannels.ModifiedBy, MessageChannels.OrganizationId]', back_populates='UsersList1')
    MessagingChannelProviders: Mapped[List['MessagingChannelProviders']] = relationship('MessagingChannelProviders', uselist=True, foreign_keys='[MessagingChannelProviders.CreatedBy, MessagingChannelProviders.OrganizationId]', back_populates='UsersList_')
    MessagingChannelProviders_: Mapped[List['MessagingChannelProviders']] = relationship('MessagingChannelProviders', uselist=True, foreign_keys='[MessagingChannelProviders.ModifiedBy, MessagingChannelProviders.OrganizationId]', back_populates='UsersList1')
    MetricCatalog: Mapped[List['MetricCatalog']] = relationship('MetricCatalog', uselist=True, foreign_keys='[MetricCatalog.CreatedBy, MetricCatalog.OrganizationId]', back_populates='UsersList_')
    MetricCatalog_: Mapped[List['MetricCatalog']] = relationship('MetricCatalog', uselist=True, foreign_keys='[MetricCatalog.ModifiedBy, MetricCatalog.OrganizationId]', back_populates='UsersList1')
    Notifications: Mapped[List['Notifications']] = relationship('Notifications', uselist=True, foreign_keys='[Notifications.CreatedBy, Notifications.OrganizationId]', back_populates='UsersList_')
    Notifications_: Mapped[List['Notifications']] = relationship('Notifications', uselist=True, foreign_keys='[Notifications.ModifiedBy, Notifications.OrganizationId]', back_populates='UsersList1')
    Notifications1: Mapped[List['Notifications']] = relationship('Notifications', uselist=True, foreign_keys='[Notifications.UserId, Notifications.OrganizationId]', back_populates='UsersList2')
    OrgAIModelConfig: Mapped[List['OrgAIModelConfig']] = relationship('OrgAIModelConfig', uselist=True, foreign_keys='[OrgAIModelConfig.CreatedBy, OrgAIModelConfig.OrganizationId]', back_populates='UsersList_')
    OrgAIModelConfig_: Mapped[List['OrgAIModelConfig']] = relationship('OrgAIModelConfig', uselist=True, foreign_keys='[OrgAIModelConfig.ModifiedBy, OrgAIModelConfig.OrganizationId]', back_populates='UsersList1')
    OrgCustomTemplate: Mapped[List['OrgCustomTemplate']] = relationship('OrgCustomTemplate', uselist=True, foreign_keys='[OrgCustomTemplate.CreatedBy, OrgCustomTemplate.OrganizationId]', back_populates='UsersList_')
    OrgCustomTemplate_: Mapped[List['OrgCustomTemplate']] = relationship('OrgCustomTemplate', uselist=True, foreign_keys='[OrgCustomTemplate.ModifiedBy, OrgCustomTemplate.OrganizationId]', back_populates='UsersList1')
    OrgDocs: Mapped[List['OrgDocs']] = relationship('OrgDocs', uselist=True, foreign_keys='[OrgDocs.CreatedBy, OrgDocs.OrganizationId]', back_populates='UsersList_')
    OrgDocs_: Mapped[List['OrgDocs']] = relationship('OrgDocs', uselist=True, foreign_keys='[OrgDocs.ModifiedBy, OrgDocs.OrganizationId]', back_populates='UsersList1')
    OrgDocumentFileTypes: Mapped[List['OrgDocumentFileTypes']] = relationship('OrgDocumentFileTypes', uselist=True, foreign_keys='[OrgDocumentFileTypes.CreatedBy, OrgDocumentFileTypes.OrganizationId]', back_populates='UsersList_')
    OrgDocumentFileTypes_: Mapped[List['OrgDocumentFileTypes']] = relationship('OrgDocumentFileTypes', uselist=True, foreign_keys='[OrgDocumentFileTypes.ModifiedBy, OrgDocumentFileTypes.OrganizationId]', back_populates='UsersList1')
    OrgTemplateStatus: Mapped[List['OrgTemplateStatus']] = relationship('OrgTemplateStatus', uselist=True, foreign_keys='[OrgTemplateStatus.CreatedBy, OrgTemplateStatus.OrganizationId]', back_populates='UsersList_')
    OrgTemplateStatus_: Mapped[List['OrgTemplateStatus']] = relationship('OrgTemplateStatus', uselist=True, foreign_keys='[OrgTemplateStatus.ModifiedBy, OrgTemplateStatus.OrganizationId]', back_populates='UsersList1')
    OrganizationAddresses: Mapped[List['OrganizationAddresses']] = relationship('OrganizationAddresses', uselist=True, foreign_keys='[OrganizationAddresses.CreatedBy, OrganizationAddresses.OrganizationId]', back_populates='UsersList_')
    OrganizationAddresses_: Mapped[List['OrganizationAddresses']] = relationship('OrganizationAddresses', uselist=True, foreign_keys='[OrganizationAddresses.ModifiedBy, OrganizationAddresses.OrganizationId]', back_populates='UsersList1')
    OrganizationChannelProviderConfig: Mapped[List['OrganizationChannelProviderConfig']] = relationship('OrganizationChannelProviderConfig', uselist=True, foreign_keys='[OrganizationChannelProviderConfig.CreatedBy, OrganizationChannelProviderConfig.OrganizationId]', back_populates='UsersList_')
    OrganizationChannelProviderConfig_: Mapped[List['OrganizationChannelProviderConfig']] = relationship('OrganizationChannelProviderConfig', uselist=True, foreign_keys='[OrganizationChannelProviderConfig.ModifiedBy, OrganizationChannelProviderConfig.OrganizationId]', back_populates='UsersList1')
    OrganizationContacts: Mapped[List['OrganizationContacts']] = relationship('OrganizationContacts', uselist=True, foreign_keys='[OrganizationContacts.CreatedBy, OrganizationContacts.OrganizationId]', back_populates='UsersList_')
    OrganizationContacts_: Mapped[List['OrganizationContacts']] = relationship('OrganizationContacts', uselist=True, foreign_keys='[OrganizationContacts.ModifiedBy, OrganizationContacts.OrganizationId]', back_populates='UsersList1')
    OrganizationLogo: Mapped[List['OrganizationLogo']] = relationship('OrganizationLogo', uselist=True, foreign_keys='[OrganizationLogo.CreatedBy, OrganizationLogo.OrganizationId]', back_populates='UsersList_')
    OrganizationLogo_: Mapped[List['OrganizationLogo']] = relationship('OrganizationLogo', uselist=True, foreign_keys='[OrganizationLogo.ModifiedBy, OrganizationLogo.OrganizationId]', back_populates='UsersList1')
    OrganizationPreferences: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, foreign_keys='[OrganizationPreferences.CreatedBy, OrganizationPreferences.OrganizationId]', back_populates='UsersList_')
    OrganizationPreferences_: Mapped[List['OrganizationPreferences']] = relationship('OrganizationPreferences', uselist=True, foreign_keys='[OrganizationPreferences.ModifiedBy, OrganizationPreferences.OrganizationId]', back_populates='UsersList1')
    OrganizationSocialLinks: Mapped[List['OrganizationSocialLinks']] = relationship('OrganizationSocialLinks', uselist=True, foreign_keys='[OrganizationSocialLinks.CreatedBy, OrganizationSocialLinks.OrganizationId]', back_populates='UsersList_')
    OrganizationSocialLinks_: Mapped[List['OrganizationSocialLinks']] = relationship('OrganizationSocialLinks', uselist=True, foreign_keys='[OrganizationSocialLinks.ModifiedBy, OrganizationSocialLinks.OrganizationId]', back_populates='UsersList1')
    PeopleList: Mapped[List['PeopleList']] = relationship('PeopleList', uselist=True, foreign_keys='[PeopleList.CreatedBy, PeopleList.OrganizationId]', back_populates='UsersList_')
    PeopleList_: Mapped[List['PeopleList']] = relationship('PeopleList', uselist=True, foreign_keys='[PeopleList.ModifiedBy, PeopleList.OrganizationId]', back_populates='UsersList1')
    Roles: Mapped[List['Roles']] = relationship('Roles', uselist=True, foreign_keys='[Roles.CreatedBy, Roles.OrganizationId]', back_populates='UsersList_')
    Roles_: Mapped[List['Roles']] = relationship('Roles', uselist=True, foreign_keys='[Roles.ModifiedBy, Roles.OrganizationId]', back_populates='UsersList1')
    SegmentationGroup: Mapped[List['SegmentationGroup']] = relationship('SegmentationGroup', uselist=True, foreign_keys='[SegmentationGroup.CreatedBy, SegmentationGroup.OrganizationId]', back_populates='UsersList_')
    SegmentationGroup_: Mapped[List['SegmentationGroup']] = relationship('SegmentationGroup', uselist=True, foreign_keys='[SegmentationGroup.ModifiedBy, SegmentationGroup.OrganizationId]', back_populates='UsersList1')
    ShorternUrls: Mapped[List['ShorternUrls']] = relationship('ShorternUrls', uselist=True, foreign_keys='[ShorternUrls.CreatedBy, ShorternUrls.OrganizationId]', back_populates='UsersList_')
    ShorternUrls_: Mapped[List['ShorternUrls']] = relationship('ShorternUrls', uselist=True, foreign_keys='[ShorternUrls.ModifiedBy, ShorternUrls.OrganizationId]', back_populates='UsersList1')
    StorageProviders: Mapped[List['StorageProviders']] = relationship('StorageProviders', uselist=True, foreign_keys='[StorageProviders.CreatedBy, StorageProviders.OrganizationId]', back_populates='UsersList_')
    StorageProviders_: Mapped[List['StorageProviders']] = relationship('StorageProviders', uselist=True, foreign_keys='[StorageProviders.ModifiedBy, StorageProviders.OrganizationId]', back_populates='UsersList1')
    StorageSettings: Mapped[List['StorageSettings']] = relationship('StorageSettings', uselist=True, foreign_keys='[StorageSettings.CreatedBy, StorageSettings.OrganizationId]', back_populates='UsersList_')
    StorageSettings_: Mapped[List['StorageSettings']] = relationship('StorageSettings', uselist=True, foreign_keys='[StorageSettings.ModifiedBy, StorageSettings.OrganizationId]', back_populates='UsersList1')
    SupportTickets: Mapped[List['SupportTickets']] = relationship('SupportTickets', uselist=True, foreign_keys='[SupportTickets.AssignedToUserId, SupportTickets.OrganizationId]', back_populates='UsersList_')
    SupportTickets_: Mapped[List['SupportTickets']] = relationship('SupportTickets', uselist=True, foreign_keys='[SupportTickets.CreatedBy, SupportTickets.OrganizationId]', back_populates='UsersList1')
    SupportTickets1: Mapped[List['SupportTickets']] = relationship('SupportTickets', uselist=True, foreign_keys='[SupportTickets.ModifiedBy, SupportTickets.OrganizationId]', back_populates='UsersList2')
    SurveyCategories: Mapped[List['SurveyCategories']] = relationship('SurveyCategories', uselist=True, foreign_keys='[SurveyCategories.CreatedBy, SurveyCategories.OrganizationId]', back_populates='UsersList_')
    SurveyCategories_: Mapped[List['SurveyCategories']] = relationship('SurveyCategories', uselist=True, foreign_keys='[SurveyCategories.ModifiedBy, SurveyCategories.OrganizationId]', back_populates='UsersList1')
    TagCategory: Mapped[List['TagCategory']] = relationship('TagCategory', uselist=True, foreign_keys='[TagCategory.CreatedBy, TagCategory.OrganizationId]', back_populates='UsersList_')
    TagCategory_: Mapped[List['TagCategory']] = relationship('TagCategory', uselist=True, foreign_keys='[TagCategory.ModifiedBy, TagCategory.OrganizationId]', back_populates='UsersList1')
    Tags: Mapped[List['Tags']] = relationship('Tags', uselist=True, foreign_keys='[Tags.CreatedBy, Tags.OrganizationId]', back_populates='UsersList_')
    Tags_: Mapped[List['Tags']] = relationship('Tags', uselist=True, foreign_keys='[Tags.ModifiedBy, Tags.OrganizationId]', back_populates='UsersList1')
    TemplateShelfsOrg: Mapped[List['TemplateShelfsOrg']] = relationship('TemplateShelfsOrg', uselist=True, foreign_keys='[TemplateShelfsOrg.CreatedBy, TemplateShelfsOrg.OrganizationId]', back_populates='UsersList_')
    TemplateShelfsOrg_: Mapped[List['TemplateShelfsOrg']] = relationship('TemplateShelfsOrg', uselist=True, foreign_keys='[TemplateShelfsOrg.ModifiedBy, TemplateShelfsOrg.OrganizationId]', back_populates='UsersList1')
    TemplateTaskFieldMappings: Mapped[List['TemplateTaskFieldMappings']] = relationship('TemplateTaskFieldMappings', uselist=True, foreign_keys='[TemplateTaskFieldMappings.CreatedBy, TemplateTaskFieldMappings.OrganizationId]', back_populates='UsersList_')
    TemplateTaskFieldMappings_: Mapped[List['TemplateTaskFieldMappings']] = relationship('TemplateTaskFieldMappings', uselist=True, foreign_keys='[TemplateTaskFieldMappings.ModifiedBy, TemplateTaskFieldMappings.OrganizationId]', back_populates='UsersList1')
    UserGroups: Mapped[List['UserGroups']] = relationship('UserGroups', uselist=True, foreign_keys='[UserGroups.CreatedBy, UserGroups.OrganizationId]', back_populates='UsersList_')
    UserGroups_: Mapped[List['UserGroups']] = relationship('UserGroups', uselist=True, foreign_keys='[UserGroups.ModifiedBy, UserGroups.OrganizationId]', back_populates='UsersList1')
    UserMangement: Mapped[List['UserMangement']] = relationship('UserMangement', uselist=True, back_populates='UsersList_')
    UserProfilePics: Mapped[List['UserProfilePics']] = relationship('UserProfilePics', uselist=True, foreign_keys='[UserProfilePics.CreatedBy, UserProfilePics.OrganizationId]', back_populates='UsersList_')
    UserProfilePics_: Mapped[List['UserProfilePics']] = relationship('UserProfilePics', uselist=True, foreign_keys='[UserProfilePics.ModifiedBy, UserProfilePics.OrganizationId]', back_populates='UsersList1')
    UserSettings: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, foreign_keys='[UserSettings.CreatedBy, UserSettings.OrganizationId]', back_populates='UsersList_')
    UserSettings_: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, foreign_keys='[UserSettings.ModifiedBy, UserSettings.OrganizationId]', back_populates='UsersList1')
    UserSettings1: Mapped[List['UserSettings']] = relationship('UserSettings', uselist=True, foreign_keys='[UserSettings.UserId, UserSettings.OrganizationId]', back_populates='UsersList2')
    WorkflowTemplateTable: Mapped[List['WorkflowTemplateTable']] = relationship('WorkflowTemplateTable', uselist=True, foreign_keys='[WorkflowTemplateTable.CreatedBy, WorkflowTemplateTable.OrganizationId]', back_populates='UsersList_')
    WorkflowTemplateTable_: Mapped[List['WorkflowTemplateTable']] = relationship('WorkflowTemplateTable', uselist=True, foreign_keys='[WorkflowTemplateTable.ModifiedBy, WorkflowTemplateTable.OrganizationId]', back_populates='UsersList1')
    WorkingTimeTemplateTable: Mapped[List['WorkingTimeTemplateTable']] = relationship('WorkingTimeTemplateTable', uselist=True, foreign_keys='[WorkingTimeTemplateTable.CreatedBy, WorkingTimeTemplateTable.OrganizationId]', back_populates='UsersList_')
    WorkingTimeTemplateTable_: Mapped[List['WorkingTimeTemplateTable']] = relationship('WorkingTimeTemplateTable', uselist=True, foreign_keys='[WorkingTimeTemplateTable.ModifiedBy, WorkingTimeTemplateTable.OrganizationId]', back_populates='UsersList1')
    ABTesting: Mapped[List['ABTesting']] = relationship('ABTesting', uselist=True, foreign_keys='[ABTesting.CreatedBy, ABTesting.OrganizationId]', back_populates='UsersList_')
    ABTesting_: Mapped[List['ABTesting']] = relationship('ABTesting', uselist=True, foreign_keys='[ABTesting.ModifiedBy, ABTesting.OrganizationId]', back_populates='UsersList1')
    AIModelPricing: Mapped[List['AIModelPricing']] = relationship('AIModelPricing', uselist=True, foreign_keys='[AIModelPricing.CreatedBy, AIModelPricing.OrganizationId]', back_populates='UsersList_')
    AIModelPricing_: Mapped[List['AIModelPricing']] = relationship('AIModelPricing', uselist=True, foreign_keys='[AIModelPricing.ModifiedBy, AIModelPricing.OrganizationId]', back_populates='UsersList1')
    AIModelUsageLogs: Mapped[List['AIModelUsageLogs']] = relationship('AIModelUsageLogs', uselist=True, foreign_keys='[AIModelUsageLogs.CreatedBy, AIModelUsageLogs.OrganizationId]', back_populates='UsersList_')
    AIModelUsageLogs_: Mapped[List['AIModelUsageLogs']] = relationship('AIModelUsageLogs', uselist=True, foreign_keys='[AIModelUsageLogs.ModifiedBy, AIModelUsageLogs.OrganizationId]', back_populates='UsersList1')
    Associations: Mapped[List['Associations']] = relationship('Associations', uselist=True, foreign_keys='[Associations.CreatedBy, Associations.OrganizationId]', back_populates='UsersList_')
    Associations_: Mapped[List['Associations']] = relationship('Associations', uselist=True, foreign_keys='[Associations.ModifiedBy, Associations.OrganizationId]', back_populates='UsersList1')
    BoardCardTypes: Mapped[List['BoardCardTypes']] = relationship('BoardCardTypes', uselist=True, foreign_keys='[BoardCardTypes.CreatedBy, BoardCardTypes.OrganizationId]', back_populates='UsersList_')
    BoardCardTypes_: Mapped[List['BoardCardTypes']] = relationship('BoardCardTypes', uselist=True, foreign_keys='[BoardCardTypes.ModifiedBy, BoardCardTypes.OrganizationId]', back_populates='UsersList1')
    BoardMembers: Mapped[List['BoardMembers']] = relationship('BoardMembers', uselist=True, foreign_keys='[BoardMembers.CreatedBy, BoardMembers.OrganizationId]', back_populates='UsersList_')
    BoardMembers_: Mapped[List['BoardMembers']] = relationship('BoardMembers', uselist=True, foreign_keys='[BoardMembers.ModifiedBy, BoardMembers.OrganizationId]', back_populates='UsersList1')
    BoardMembers1: Mapped[List['BoardMembers']] = relationship('BoardMembers', uselist=True, foreign_keys='[BoardMembers.UserId, BoardMembers.OrganizationId]', back_populates='UsersList2')
    BoardSettings: Mapped[List['BoardSettings']] = relationship('BoardSettings', uselist=True, foreign_keys='[BoardSettings.BoardOwnerName, BoardSettings.OrganizationId]', back_populates='UsersList_')
    BoardSettings_: Mapped[List['BoardSettings']] = relationship('BoardSettings', uselist=True, foreign_keys='[BoardSettings.CreatedBy, BoardSettings.OrganizationId]', back_populates='UsersList1')
    BoardSettings1: Mapped[List['BoardSettings']] = relationship('BoardSettings', uselist=True, foreign_keys='[BoardSettings.ModifiedBy, BoardSettings.OrganizationId]', back_populates='UsersList2')
    BrandKitFavicons: Mapped[List['BrandKitFavicons']] = relationship('BrandKitFavicons', uselist=True, foreign_keys='[BrandKitFavicons.CreatedBy, BrandKitFavicons.OrganizationId]', back_populates='UsersList_')
    BrandKitFavicons_: Mapped[List['BrandKitFavicons']] = relationship('BrandKitFavicons', uselist=True, foreign_keys='[BrandKitFavicons.ModifiedBy, BrandKitFavicons.OrganizationId]', back_populates='UsersList1')
    BrandKitLogos: Mapped[List['BrandKitLogos']] = relationship('BrandKitLogos', uselist=True, foreign_keys='[BrandKitLogos.CreatedBy, BrandKitLogos.OrganizationId]', back_populates='UsersList_')
    BrandKitLogos_: Mapped[List['BrandKitLogos']] = relationship('BrandKitLogos', uselist=True, foreign_keys='[BrandKitLogos.ModifiedBy, BrandKitLogos.OrganizationId]', back_populates='UsersList1')
    BrandkitColors: Mapped[List['BrandkitColors']] = relationship('BrandkitColors', uselist=True, foreign_keys='[BrandkitColors.CreatedBy, BrandkitColors.OrganizationId]', back_populates='UsersList_')
    BrandkitColors_: Mapped[List['BrandkitColors']] = relationship('BrandkitColors', uselist=True, foreign_keys='[BrandkitColors.ModifiedBy, BrandkitColors.OrganizationId]', back_populates='UsersList1')
    BrandkitFonts: Mapped[List['BrandkitFonts']] = relationship('BrandkitFonts', uselist=True, foreign_keys='[BrandkitFonts.CreatedBy, BrandkitFonts.OrganizationId]', back_populates='UsersList_')
    BrandkitFonts_: Mapped[List['BrandkitFonts']] = relationship('BrandkitFonts', uselist=True, foreign_keys='[BrandkitFonts.ModifiedBy, BrandkitFonts.OrganizationId]', back_populates='UsersList1')
    BrandkitReferences: Mapped[List['BrandkitReferences']] = relationship('BrandkitReferences', uselist=True, foreign_keys='[BrandkitReferences.CreatedBy, BrandkitReferences.OrganizationId]', back_populates='UsersList_')
    BrandkitReferences_: Mapped[List['BrandkitReferences']] = relationship('BrandkitReferences', uselist=True, foreign_keys='[BrandkitReferences.ModifiedBy, BrandkitReferences.OrganizationId]', back_populates='UsersList1')
    BrandproductServices: Mapped[List['BrandproductServices']] = relationship('BrandproductServices', uselist=True, foreign_keys='[BrandproductServices.CreatedBy, BrandproductServices.OrganizationId]', back_populates='UsersList_')
    BrandproductServices_: Mapped[List['BrandproductServices']] = relationship('BrandproductServices', uselist=True, foreign_keys='[BrandproductServices.ModifiedBy, BrandproductServices.OrganizationId]', back_populates='UsersList1')
    Campaigns: Mapped[List['Campaigns']] = relationship('Campaigns', uselist=True, foreign_keys='[Campaigns.CreatedBy, Campaigns.OrganizationId]', back_populates='UsersList_')
    Campaigns_: Mapped[List['Campaigns']] = relationship('Campaigns', uselist=True, foreign_keys='[Campaigns.ModifiedBy, Campaigns.OrganizationId]', back_populates='UsersList1')
    CompaniesProductServices: Mapped[List['CompaniesProductServices']] = relationship('CompaniesProductServices', uselist=True, foreign_keys='[CompaniesProductServices.CreatedBy, CompaniesProductServices.OrganizationId]', back_populates='UsersList_')
    CompaniesProductServices_: Mapped[List['CompaniesProductServices']] = relationship('CompaniesProductServices', uselist=True, foreign_keys='[CompaniesProductServices.ModifiedBy, CompaniesProductServices.OrganizationId]', back_populates='UsersList1')
    CompanyAddress: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, foreign_keys='[CompanyAddress.CreatedBy, CompanyAddress.OrganizationId]', back_populates='UsersList_')
    CompanyAddress_: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, foreign_keys='[CompanyAddress.ModifiedBy, CompanyAddress.OrganizationId]', back_populates='UsersList1')
    CompanyContacts: Mapped[List['CompanyContacts']] = relationship('CompanyContacts', uselist=True, foreign_keys='[CompanyContacts.CreatedBy, CompanyContacts.OrganizationId]', back_populates='UsersList_')
    CompanyContacts_: Mapped[List['CompanyContacts']] = relationship('CompanyContacts', uselist=True, foreign_keys='[CompanyContacts.ModifiedBy, CompanyContacts.OrganizationId]', back_populates='UsersList1')
    CompanySociallinks: Mapped[List['CompanySociallinks']] = relationship('CompanySociallinks', uselist=True, foreign_keys='[CompanySociallinks.CreatedBy, CompanySociallinks.OrganizationId]', back_populates='UsersList_')
    CompanySociallinks_: Mapped[List['CompanySociallinks']] = relationship('CompanySociallinks', uselist=True, foreign_keys='[CompanySociallinks.ModifiedBy, CompanySociallinks.OrganizationId]', back_populates='UsersList1')
    ContactAddreses: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, foreign_keys='[ContactAddreses.CreatedBy, ContactAddreses.OrganizationId]', back_populates='UsersList_')
    ContactAddreses_: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, foreign_keys='[ContactAddreses.ModifiedBy, ContactAddreses.OrganizationId]', back_populates='UsersList1')
    ContactBusinessCard: Mapped[List['ContactBusinessCard']] = relationship('ContactBusinessCard', uselist=True, foreign_keys='[ContactBusinessCard.CreatedBy, ContactBusinessCard.OrganizationId]', back_populates='UsersList_')
    ContactBusinessCard_: Mapped[List['ContactBusinessCard']] = relationship('ContactBusinessCard', uselist=True, foreign_keys='[ContactBusinessCard.ModifiedBy, ContactBusinessCard.OrganizationId]', back_populates='UsersList1')
    ContactChannelMapping: Mapped[List['ContactChannelMapping']] = relationship('ContactChannelMapping', uselist=True, foreign_keys='[ContactChannelMapping.CreatedBy, ContactChannelMapping.OrganizationId]', back_populates='UsersList_')
    ContactChannelMapping_: Mapped[List['ContactChannelMapping']] = relationship('ContactChannelMapping', uselist=True, foreign_keys='[ContactChannelMapping.ModifiedBy, ContactChannelMapping.OrganizationId]', back_populates='UsersList1')
    ContactNotes: Mapped[List['ContactNotes']] = relationship('ContactNotes', uselist=True, foreign_keys='[ContactNotes.CreatedBy, ContactNotes.OrganizationId]', back_populates='UsersList_')
    ContactNotes_: Mapped[List['ContactNotes']] = relationship('ContactNotes', uselist=True, foreign_keys='[ContactNotes.ModifiedBy, ContactNotes.OrganizationId]', back_populates='UsersList1')
    ContactNotes1: Mapped[List['ContactNotes']] = relationship('ContactNotes', uselist=True, foreign_keys='[ContactNotes.NotesBy, ContactNotes.OrganizationId]', back_populates='UsersList2')
    ContactPreferences: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, foreign_keys='[ContactPreferences.CreatedBy, ContactPreferences.OrganizationId]', back_populates='UsersList_')
    ContactPreferences_: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, foreign_keys='[ContactPreferences.ModifiedBy, ContactPreferences.OrganizationId]', back_populates='UsersList1')
    ContactProfilePicture: Mapped[List['ContactProfilePicture']] = relationship('ContactProfilePicture', uselist=True, foreign_keys='[ContactProfilePicture.CreatedBy, ContactProfilePicture.OrganizationId]', back_populates='UsersList_')
    ContactProfilePicture_: Mapped[List['ContactProfilePicture']] = relationship('ContactProfilePicture', uselist=True, foreign_keys='[ContactProfilePicture.ModifiedBy, ContactProfilePicture.OrganizationId]', back_populates='UsersList1')
    CustomFields: Mapped[List['CustomFields']] = relationship('CustomFields', uselist=True, foreign_keys='[CustomFields.CreatedBy, CustomFields.OrganizationId]', back_populates='UsersList_')
    CustomFields_: Mapped[List['CustomFields']] = relationship('CustomFields', uselist=True, foreign_keys='[CustomFields.ModifiedBy, CustomFields.OrganizationId]', back_populates='UsersList1')
    DataImportErrorLogs: Mapped[List['DataImportErrorLogs']] = relationship('DataImportErrorLogs', uselist=True, foreign_keys='[DataImportErrorLogs.CreatedBy, DataImportErrorLogs.OrganizationId]', back_populates='UsersList_')
    DataImportErrorLogs_: Mapped[List['DataImportErrorLogs']] = relationship('DataImportErrorLogs', uselist=True, foreign_keys='[DataImportErrorLogs.ModifiedBy, DataImportErrorLogs.OrganizationId]', back_populates='UsersList1')
    Demographic: Mapped[List['Demographic']] = relationship('Demographic', uselist=True, foreign_keys='[Demographic.CreatedBy, Demographic.OrganizationId]', back_populates='UsersList_')
    Demographic_: Mapped[List['Demographic']] = relationship('Demographic', uselist=True, foreign_keys='[Demographic.ModifiedBy, Demographic.OrganizationId]', back_populates='UsersList1')
    OrgChannelProviderLogs: Mapped[List['OrgChannelProviderLogs']] = relationship('OrgChannelProviderLogs', uselist=True, foreign_keys='[OrgChannelProviderLogs.CreatedBy, OrgChannelProviderLogs.OrganizationId]', back_populates='UsersList_')
    OrgChannelProviderLogs_: Mapped[List['OrgChannelProviderLogs']] = relationship('OrgChannelProviderLogs', uselist=True, foreign_keys='[OrgChannelProviderLogs.ModifiedBy, OrgChannelProviderLogs.OrganizationId]', back_populates='UsersList1')
    OrgKnowledgeBaseEntries: Mapped[List['OrgKnowledgeBaseEntries']] = relationship('OrgKnowledgeBaseEntries', uselist=True, foreign_keys='[OrgKnowledgeBaseEntries.CreatedBy, OrgKnowledgeBaseEntries.OrganizationId]', back_populates='UsersList_')
    OrgKnowledgeBaseEntries_: Mapped[List['OrgKnowledgeBaseEntries']] = relationship('OrgKnowledgeBaseEntries', uselist=True, foreign_keys='[OrgKnowledgeBaseEntries.ModifiedBy, OrgKnowledgeBaseEntries.OrganizationId]', back_populates='UsersList1')
    OrgKnowledgeBaseEntries1: Mapped[List['OrgKnowledgeBaseEntries']] = relationship('OrgKnowledgeBaseEntries', uselist=True, foreign_keys='[OrgKnowledgeBaseEntries.UploadedByUser, OrgKnowledgeBaseEntries.OrganizationId]', back_populates='UsersList2')
    OrgNotificationPreferences: Mapped[List['OrgNotificationPreferences']] = relationship('OrgNotificationPreferences', uselist=True, foreign_keys='[OrgNotificationPreferences.CreatedBy, OrgNotificationPreferences.OrganizationId]', back_populates='UsersList_')
    OrgNotificationPreferences_: Mapped[List['OrgNotificationPreferences']] = relationship('OrgNotificationPreferences', uselist=True, foreign_keys='[OrgNotificationPreferences.ModifiedBy, OrgNotificationPreferences.OrganizationId]', back_populates='UsersList1')
    PeopleListValue: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, foreign_keys='[PeopleListValue.CreatedBy, PeopleListValue.OrganizationId]', back_populates='UsersList_')
    PeopleListValue_: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, foreign_keys='[PeopleListValue.ModifiedBy, PeopleListValue.OrganizationId]', back_populates='UsersList1')
    RolePrivileges: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, foreign_keys='[RolePrivileges.CreatedBy, RolePrivileges.OrganizationId]', back_populates='UsersList_')
    RolePrivileges_: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, foreign_keys='[RolePrivileges.ModifiedBy, RolePrivileges.OrganizationId]', back_populates='UsersList1')
    Shelfs: Mapped[List['Shelfs']] = relationship('Shelfs', uselist=True, foreign_keys='[Shelfs.CreatedBy, Shelfs.OrganizationId]', back_populates='UsersList_')
    Shelfs_: Mapped[List['Shelfs']] = relationship('Shelfs', uselist=True, foreign_keys='[Shelfs.ModifiedBy, Shelfs.OrganizationId]', back_populates='UsersList1')
    Status: Mapped[List['Status']] = relationship('Status', uselist=True, foreign_keys='[Status.CreatedBy, Status.OrganizationId]', back_populates='UsersList_')
    Status_: Mapped[List['Status']] = relationship('Status', uselist=True, foreign_keys='[Status.ModifiedBy, Status.OrganizationId]', back_populates='UsersList1')
    Surveys: Mapped[List['Surveys']] = relationship('Surveys', uselist=True, foreign_keys='[Surveys.CreatedBy, Surveys.OrganizationId]', back_populates='UsersList_')
    Surveys_: Mapped[List['Surveys']] = relationship('Surveys', uselist=True, foreign_keys='[Surveys.ModifiedBy, Surveys.OrganizationId]', back_populates='UsersList1')
    UserGroupMappings: Mapped[List['UserGroupMappings']] = relationship('UserGroupMappings', uselist=True, foreign_keys='[UserGroupMappings.CreatedBy, UserGroupMappings.OrganizationId]', back_populates='UsersList_')
    UserGroupMappings_: Mapped[List['UserGroupMappings']] = relationship('UserGroupMappings', uselist=True, foreign_keys='[UserGroupMappings.ModifiedBy, UserGroupMappings.OrganizationId]', back_populates='UsersList1')
    UserGroupMappings1: Mapped[List['UserGroupMappings']] = relationship('UserGroupMappings', uselist=True, foreign_keys='[UserGroupMappings.UserId, UserGroupMappings.OrganizationId]', back_populates='UsersList2')
    UserRemainders: Mapped[List['UserRemainders']] = relationship('UserRemainders', uselist=True, foreign_keys='[UserRemainders.CreatedBy, UserRemainders.OrganizationId]', back_populates='UsersList_')
    UserRemainders_: Mapped[List['UserRemainders']] = relationship('UserRemainders', uselist=True, foreign_keys='[UserRemainders.ModifiedBy, UserRemainders.OrganizationId]', back_populates='UsersList1')
    UserRemainders1: Mapped[List['UserRemainders']] = relationship('UserRemainders', uselist=True, foreign_keys='[UserRemainders.UserId, UserRemainders.OrganizationId]', back_populates='UsersList2')
    UserRoleMappings: Mapped[List['UserRoleMappings']] = relationship('UserRoleMappings', uselist=True, foreign_keys='[UserRoleMappings.CreatedBy, UserRoleMappings.OrganizationId]', back_populates='UsersList_')
    UserRoleMappings_: Mapped[List['UserRoleMappings']] = relationship('UserRoleMappings', uselist=True, foreign_keys='[UserRoleMappings.ModifiedBy, UserRoleMappings.OrganizationId]', back_populates='UsersList1')
    UserRoleMappings1: Mapped[List['UserRoleMappings']] = relationship('UserRoleMappings', uselist=True, foreign_keys='[UserRoleMappings.UserId, UserRoleMappings.OrganizationId]', back_populates='UsersList2')
    WorkFlowTrackingTable: Mapped[List['WorkFlowTrackingTable']] = relationship('WorkFlowTrackingTable', uselist=True, foreign_keys='[WorkFlowTrackingTable.CreatedBy, WorkFlowTrackingTable.OrganizationId]', back_populates='UsersList_')
    WorkFlowTrackingTable_: Mapped[List['WorkFlowTrackingTable']] = relationship('WorkFlowTrackingTable', uselist=True, foreign_keys='[WorkFlowTrackingTable.ModifiedBy, WorkFlowTrackingTable.OrganizationId]', back_populates='UsersList1')
    WorkflowTemplateLines: Mapped[List['WorkflowTemplateLines']] = relationship('WorkflowTemplateLines', uselist=True, foreign_keys='[WorkflowTemplateLines.CreatedBy, WorkflowTemplateLines.OrganizationId]', back_populates='UsersList_')
    WorkflowTemplateLines_: Mapped[List['WorkflowTemplateLines']] = relationship('WorkflowTemplateLines', uselist=True, foreign_keys='[WorkflowTemplateLines.ModifiedBy, WorkflowTemplateLines.OrganizationId]', back_populates='UsersList1')
    WorkingTimeTemplateLines: Mapped[List['WorkingTimeTemplateLines']] = relationship('WorkingTimeTemplateLines', uselist=True, foreign_keys='[WorkingTimeTemplateLines.CreatedBy, WorkingTimeTemplateLines.OrganizationId]', back_populates='UsersList_')
    WorkingTimeTemplateLines_: Mapped[List['WorkingTimeTemplateLines']] = relationship('WorkingTimeTemplateLines', uselist=True, foreign_keys='[WorkingTimeTemplateLines.ModifiedBy, WorkingTimeTemplateLines.OrganizationId]', back_populates='UsersList1')
    AssociationsFieldConfigurations: Mapped[List['AssociationsFieldConfigurations']] = relationship('AssociationsFieldConfigurations', uselist=True, foreign_keys='[AssociationsFieldConfigurations.CreatedBy, AssociationsFieldConfigurations.OrganizationId]', back_populates='UsersList_')
    AssociationsFieldConfigurations_: Mapped[List['AssociationsFieldConfigurations']] = relationship('AssociationsFieldConfigurations', uselist=True, foreign_keys='[AssociationsFieldConfigurations.ModifiedBy, AssociationsFieldConfigurations.OrganizationId]', back_populates='UsersList1')
    BroadcastLog: Mapped[List['BroadcastLog']] = relationship('BroadcastLog', uselist=True, foreign_keys='[BroadcastLog.CreatedBy, BroadcastLog.OrganizationId]', back_populates='UsersList_')
    BroadcastLog_: Mapped[List['BroadcastLog']] = relationship('BroadcastLog', uselist=True, foreign_keys='[BroadcastLog.ModifiedBy, BroadcastLog.OrganizationId]', back_populates='UsersList1')
    CampaignAssets: Mapped[List['CampaignAssets']] = relationship('CampaignAssets', uselist=True, foreign_keys='[CampaignAssets.CreatedBy, CampaignAssets.OrganizationId]', back_populates='UsersList_')
    CampaignAssets_: Mapped[List['CampaignAssets']] = relationship('CampaignAssets', uselist=True, foreign_keys='[CampaignAssets.ModifiedBy, CampaignAssets.OrganizationId]', back_populates='UsersList1')
    CampaignAudiences: Mapped[List['CampaignAudiences']] = relationship('CampaignAudiences', uselist=True, foreign_keys='[CampaignAudiences.CreatedBy, CampaignAudiences.OrganizationId]', back_populates='UsersList_')
    CampaignAudiences_: Mapped[List['CampaignAudiences']] = relationship('CampaignAudiences', uselist=True, foreign_keys='[CampaignAudiences.ModifiedBy, CampaignAudiences.OrganizationId]', back_populates='UsersList1')
    CampaignChannels: Mapped[List['CampaignChannels']] = relationship('CampaignChannels', uselist=True, foreign_keys='[CampaignChannels.CreatedBy, CampaignChannels.OrganizationId]', back_populates='UsersList_')
    CampaignChannels_: Mapped[List['CampaignChannels']] = relationship('CampaignChannels', uselist=True, foreign_keys='[CampaignChannels.ModifiedBy, CampaignChannels.OrganizationId]', back_populates='UsersList1')
    CampaignEvents: Mapped[List['CampaignEvents']] = relationship('CampaignEvents', uselist=True, foreign_keys='[CampaignEvents.CreatedBy, CampaignEvents.OrganizationId]', back_populates='UsersList_')
    CampaignEvents_: Mapped[List['CampaignEvents']] = relationship('CampaignEvents', uselist=True, foreign_keys='[CampaignEvents.ModifiedBy, CampaignEvents.OrganizationId]', back_populates='UsersList1')
    CampaignGoals: Mapped[List['CampaignGoals']] = relationship('CampaignGoals', uselist=True, foreign_keys='[CampaignGoals.CreatedBy, CampaignGoals.OrganizationId]', back_populates='UsersList_')
    CampaignGoals_: Mapped[List['CampaignGoals']] = relationship('CampaignGoals', uselist=True, foreign_keys='[CampaignGoals.ModifiedBy, CampaignGoals.OrganizationId]', back_populates='UsersList1')
    CampaignKnowledgeBase: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, foreign_keys='[CampaignKnowledgeBase.CreatedBy, CampaignKnowledgeBase.OrganizationId]', back_populates='UsersList_')
    CampaignKnowledgeBase_: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, foreign_keys='[CampaignKnowledgeBase.ModifiedBy, CampaignKnowledgeBase.OrganizationId]', back_populates='UsersList1')
    CampaignKnowledgeBase1: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, foreign_keys='[CampaignKnowledgeBase.UploadedByUser, CampaignKnowledgeBase.OrganizationId]', back_populates='UsersList2')
    CampaignSchedules: Mapped[List['CampaignSchedules']] = relationship('CampaignSchedules', uselist=True, foreign_keys='[CampaignSchedules.CreatedBy, CampaignSchedules.OrganizationId]', back_populates='UsersList_')
    CampaignSchedules_: Mapped[List['CampaignSchedules']] = relationship('CampaignSchedules', uselist=True, foreign_keys='[CampaignSchedules.ModifiedBy, CampaignSchedules.OrganizationId]', back_populates='UsersList1')
    CampaignVariants: Mapped[List['CampaignVariants']] = relationship('CampaignVariants', uselist=True, foreign_keys='[CampaignVariants.CreatedBy, CampaignVariants.OrganizationId]', back_populates='UsersList_')
    CampaignVariants_: Mapped[List['CampaignVariants']] = relationship('CampaignVariants', uselist=True, foreign_keys='[CampaignVariants.ModifiedBy, CampaignVariants.OrganizationId]', back_populates='UsersList1')
    ContactFieldConfigurations: Mapped[List['ContactFieldConfigurations']] = relationship('ContactFieldConfigurations', uselist=True, foreign_keys='[ContactFieldConfigurations.CreatedBy, ContactFieldConfigurations.OrganizationId]', back_populates='UsersList_')
    ContactFieldConfigurations_: Mapped[List['ContactFieldConfigurations']] = relationship('ContactFieldConfigurations', uselist=True, foreign_keys='[ContactFieldConfigurations.ModifiedBy, ContactFieldConfigurations.OrganizationId]', back_populates='UsersList1')
    CustomFieldListValues: Mapped[List['CustomFieldListValues']] = relationship('CustomFieldListValues', uselist=True, foreign_keys='[CustomFieldListValues.CreatedBy, CustomFieldListValues.OrganizationId]', back_populates='UsersList_')
    CustomFieldListValues_: Mapped[List['CustomFieldListValues']] = relationship('CustomFieldListValues', uselist=True, foreign_keys='[CustomFieldListValues.ModifiedBy, CustomFieldListValues.OrganizationId]', back_populates='UsersList1')
    CustomFieldTranslations: Mapped[List['CustomFieldTranslations']] = relationship('CustomFieldTranslations', uselist=True, foreign_keys='[CustomFieldTranslations.CreatedBy, CustomFieldTranslations.OrganizationId]', back_populates='UsersList_')
    CustomFieldTranslations_: Mapped[List['CustomFieldTranslations']] = relationship('CustomFieldTranslations', uselist=True, foreign_keys='[CustomFieldTranslations.ModifiedBy, CustomFieldTranslations.OrganizationId]', back_populates='UsersList1')
    CustomFieldValues: Mapped[List['CustomFieldValues']] = relationship('CustomFieldValues', uselist=True, foreign_keys='[CustomFieldValues.CreatedBy, CustomFieldValues.OrganizationId]', back_populates='UsersList_')
    CustomFieldValues_: Mapped[List['CustomFieldValues']] = relationship('CustomFieldValues', uselist=True, foreign_keys='[CustomFieldValues.ModifiedBy, CustomFieldValues.OrganizationId]', back_populates='UsersList1')
    DemographicFieldListValues: Mapped[List['DemographicFieldListValues']] = relationship('DemographicFieldListValues', uselist=True, foreign_keys='[DemographicFieldListValues.CreatedBy, DemographicFieldListValues.OrganizationId]', back_populates='UsersList_')
    DemographicFieldListValues_: Mapped[List['DemographicFieldListValues']] = relationship('DemographicFieldListValues', uselist=True, foreign_keys='[DemographicFieldListValues.ModifiedBy, DemographicFieldListValues.OrganizationId]', back_populates='UsersList1')
    DemographicFieldTranslations: Mapped[List['DemographicFieldTranslations']] = relationship('DemographicFieldTranslations', uselist=True, foreign_keys='[DemographicFieldTranslations.CreatedBy, DemographicFieldTranslations.OrganizationId]', back_populates='UsersList_')
    DemographicFieldTranslations_: Mapped[List['DemographicFieldTranslations']] = relationship('DemographicFieldTranslations', uselist=True, foreign_keys='[DemographicFieldTranslations.ModifiedBy, DemographicFieldTranslations.OrganizationId]', back_populates='UsersList1')
    DemographicFieldValues: Mapped[List['DemographicFieldValues']] = relationship('DemographicFieldValues', uselist=True, foreign_keys='[DemographicFieldValues.CreatedBy, DemographicFieldValues.OrganizationId]', back_populates='UsersList_')
    DemographicFieldValues_: Mapped[List['DemographicFieldValues']] = relationship('DemographicFieldValues', uselist=True, foreign_keys='[DemographicFieldValues.ModifiedBy, DemographicFieldValues.OrganizationId]', back_populates='UsersList1')
    StatusSettings: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, foreign_keys='[StatusSettings.CreatedBy, StatusSettings.OrganizationId]', back_populates='UsersList_')
    StatusSettings_: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, foreign_keys='[StatusSettings.ModifiedBy, StatusSettings.OrganizationId]', back_populates='UsersList1')
    Suppressions: Mapped[List['Suppressions']] = relationship('Suppressions', uselist=True, foreign_keys='[Suppressions.CreatedBy, Suppressions.OrganizationId]', back_populates='UsersList_')
    Suppressions_: Mapped[List['Suppressions']] = relationship('Suppressions', uselist=True, foreign_keys='[Suppressions.ModifiedBy, Suppressions.OrganizationId]', back_populates='UsersList1')
    SurveyDesignVersions: Mapped[List['SurveyDesignVersions']] = relationship('SurveyDesignVersions', uselist=True, foreign_keys='[SurveyDesignVersions.CreatedBy, SurveyDesignVersions.OrganizationId]', back_populates='UsersList_')
    SurveyDesignVersions_: Mapped[List['SurveyDesignVersions']] = relationship('SurveyDesignVersions', uselist=True, foreign_keys='[SurveyDesignVersions.ModifiedBy, SurveyDesignVersions.OrganizationId]', back_populates='UsersList1')
    SurveyResponses: Mapped[List['SurveyResponses']] = relationship('SurveyResponses', uselist=True, foreign_keys='[SurveyResponses.CreatedBy, SurveyResponses.OrganizationId]', back_populates='UsersList_')
    SurveyResponses_: Mapped[List['SurveyResponses']] = relationship('SurveyResponses', uselist=True, foreign_keys='[SurveyResponses.ModifiedBy, SurveyResponses.OrganizationId]', back_populates='UsersList1')
    SurveyStats: Mapped[List['SurveyStats']] = relationship('SurveyStats', uselist=True, foreign_keys='[SurveyStats.CreatedBy, SurveyStats.OrganizationId]', back_populates='UsersList_')
    SurveyStats_: Mapped[List['SurveyStats']] = relationship('SurveyStats', uselist=True, foreign_keys='[SurveyStats.ModifiedBy, SurveyStats.OrganizationId]', back_populates='UsersList1')
    Tasks: Mapped[List['Tasks']] = relationship('Tasks', uselist=True, foreign_keys='[Tasks.CreatedBy, Tasks.OrganizationId]', back_populates='UsersList_')
    Tasks_: Mapped[List['Tasks']] = relationship('Tasks', uselist=True, foreign_keys='[Tasks.ModifiedBy, Tasks.OrganizationId]', back_populates='UsersList1')
    WorkFlowTrackingWorkItems: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, foreign_keys='[WorkFlowTrackingWorkItems.ApproverId, WorkFlowTrackingWorkItems.OrganizationId]', back_populates='UsersList_')
    WorkFlowTrackingWorkItems_: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, foreign_keys='[WorkFlowTrackingWorkItems.CreatedBy, WorkFlowTrackingWorkItems.OrganizationId]', back_populates='UsersList1')
    WorkFlowTrackingWorkItems1: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, foreign_keys='[WorkFlowTrackingWorkItems.DelegatedApproverId, WorkFlowTrackingWorkItems.OrganizationId]', back_populates='UsersList2')
    WorkFlowTrackingWorkItems2: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, foreign_keys='[WorkFlowTrackingWorkItems.ModifiedBy, WorkFlowTrackingWorkItems.OrganizationId]', back_populates='UsersList3')
    CampaignAKnowledgeBaseDocs: Mapped[List['CampaignAKnowledgeBaseDocs']] = relationship('CampaignAKnowledgeBaseDocs', uselist=True, foreign_keys='[CampaignAKnowledgeBaseDocs.CreatedBy, CampaignAKnowledgeBaseDocs.OrganizationId]', back_populates='UsersList_')
    CampaignAKnowledgeBaseDocs_: Mapped[List['CampaignAKnowledgeBaseDocs']] = relationship('CampaignAKnowledgeBaseDocs', uselist=True, foreign_keys='[CampaignAKnowledgeBaseDocs.ModifiedBy, CampaignAKnowledgeBaseDocs.OrganizationId]', back_populates='UsersList1')
    CampaignChannelMessages: Mapped[List['CampaignChannelMessages']] = relationship('CampaignChannelMessages', uselist=True, foreign_keys='[CampaignChannelMessages.CreatedBy, CampaignChannelMessages.OrganizationId]', back_populates='UsersList_')
    CampaignChannelMessages_: Mapped[List['CampaignChannelMessages']] = relationship('CampaignChannelMessages', uselist=True, foreign_keys='[CampaignChannelMessages.ModifiedBy, CampaignChannelMessages.OrganizationId]', back_populates='UsersList1')
    CampaignTargets: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, foreign_keys='[CampaignTargets.CreatedBy, CampaignTargets.OrganizationId]', back_populates='UsersList_')
    CampaignTargets_: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, foreign_keys='[CampaignTargets.ModifiedBy, CampaignTargets.OrganizationId]', back_populates='UsersList1')
    CheckLists: Mapped[List['CheckLists']] = relationship('CheckLists', uselist=True, foreign_keys='[CheckLists.CreatedBy, CheckLists.OrganizationId]', back_populates='UsersList_')
    CheckLists_: Mapped[List['CheckLists']] = relationship('CheckLists', uselist=True, foreign_keys='[CheckLists.ModifiedBy, CheckLists.OrganizationId]', back_populates='UsersList1')
    Comments: Mapped[List['Comments']] = relationship('Comments', uselist=True, foreign_keys='[Comments.CommentedBy, Comments.OrganizationId]', back_populates='UsersList_')
    Comments_: Mapped[List['Comments']] = relationship('Comments', uselist=True, foreign_keys='[Comments.CreatedBy, Comments.OrganizationId]', back_populates='UsersList1')
    Comments1: Mapped[List['Comments']] = relationship('Comments', uselist=True, foreign_keys='[Comments.ModifiedBy, Comments.OrganizationId]', back_populates='UsersList2')
    TaskDocuments: Mapped[List['TaskDocuments']] = relationship('TaskDocuments', uselist=True, foreign_keys='[TaskDocuments.CreatedBy, TaskDocuments.OrganizationId]', back_populates='UsersList_')
    TaskDocuments_: Mapped[List['TaskDocuments']] = relationship('TaskDocuments', uselist=True, foreign_keys='[TaskDocuments.ModifiedBy, TaskDocuments.OrganizationId]', back_populates='UsersList1')
    TaskLogs: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, foreign_keys='[TaskLogs.CreatedBy, TaskLogs.OrganizationId]', back_populates='UsersList_')
    TaskLogs_: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, foreign_keys='[TaskLogs.ModifiedBy, TaskLogs.OrganizationId]', back_populates='UsersList1')
    TaskLogs1: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, foreign_keys='[TaskLogs.UserId, TaskLogs.OrganizationId]', back_populates='UsersList2')
    WorkflowTrackingHistory: Mapped[List['WorkflowTrackingHistory']] = relationship('WorkflowTrackingHistory', uselist=True, foreign_keys='[WorkflowTrackingHistory.CreatedBy, WorkflowTrackingHistory.OrganizationId]', back_populates='UsersList_')
    WorkflowTrackingHistory_: Mapped[List['WorkflowTrackingHistory']] = relationship('WorkflowTrackingHistory', uselist=True, foreign_keys='[WorkflowTrackingHistory.ModifiedBy, WorkflowTrackingHistory.OrganizationId]', back_populates='UsersList1')
    WorkflowTrackingHistory1: Mapped[List['WorkflowTrackingHistory']] = relationship('WorkflowTrackingHistory', uselist=True, foreign_keys='[WorkflowTrackingHistory.UserId, WorkflowTrackingHistory.OrganizationId]', back_populates='UsersList2')


class AIModelTasks(Base):
    __tablename__ = 'AIModelTasks'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelTasks_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelTasks_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='AIModelTasks_fk2'),
        PrimaryKeyConstraint('RecId', name='AIModelTasks_pk'),
        UniqueConstraint('TaskCode', name='AIModelTasks_TaskCode_key')
    )

    TaskCode = mapped_column(String(100), nullable=False)
    TaskName = mapped_column(String(100), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='AIModelTasks')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='AIModelTasks_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='AIModelTasks')
    AIModelPricing: Mapped[List['AIModelPricing']] = relationship('AIModelPricing', uselist=True, back_populates='AIModelTasks_')


class AIModels(Base):
    __tablename__ = 'AIModels'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModels_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModels_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='AIModels_fk2'),
        PrimaryKeyConstraint('RecId', name='AIModels_pk'),
        UniqueConstraint('Code', name='AIModels_Code_key')
    )

    Name = mapped_column(String(100), nullable=False)
    Code = mapped_column(String(50), nullable=False)
    ModelType = mapped_column(Enum('Llm', 'Classifier', 'Regressor', 'Embedding', 'Segmenter', 'Summarizer', name='modeltype'), nullable=False)
    Status = mapped_column(Enum('active', 'inactive', 'deprecated', name='aimodelstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Provider = mapped_column(String(100))
    ApiEndpoint = mapped_column(String(255))
    Version = mapped_column(String(50))
    Description = mapped_column(Text)
    DefaultTemperature = mapped_column(Numeric(3, 2))
    DefaultMaxTokens = mapped_column(Text)
    ConfigJson = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='AIModels')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='AIModels_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='AIModels')
    AIModelPricing: Mapped[List['AIModelPricing']] = relationship('AIModelPricing', uselist=True, back_populates='AIModels_')
    AIModelUsageLogs: Mapped[List['AIModelUsageLogs']] = relationship('AIModelUsageLogs', uselist=True, back_populates='AIModels_')


class Boards(Base):
    __tablename__ = 'Boards'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Boards_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Boards_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Boards_fk3'),
        PrimaryKeyConstraint('RecId', name='Boards_pk'),
        UniqueConstraint('BoardId', name='Boards_BoardId_key')
    )

    BoardId = mapped_column(String(20), nullable=False, server_default=text("('BOD-'::text || (nextval('boardid_id_seq'::regclass))::text)"))
    BoardName = mapped_column(String(150), nullable=False)
    BoardType = mapped_column(Enum('Public', 'Private', name='boardtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Area = mapped_column(Integer)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Boards')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Boards_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Boards')
    BoardCardTypes: Mapped[List['BoardCardTypes']] = relationship('BoardCardTypes', uselist=True, back_populates='Boards_')
    BoardMembers: Mapped[List['BoardMembers']] = relationship('BoardMembers', uselist=True, back_populates='Boards_')
    BoardSettings: Mapped[List['BoardSettings']] = relationship('BoardSettings', uselist=True, back_populates='Boards_')
    Shelfs: Mapped[List['Shelfs']] = relationship('Shelfs', uselist=True, back_populates='Boards_')
    Status: Mapped[List['Status']] = relationship('Status', uselist=True, back_populates='Boards_')
    StatusSettings: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, back_populates='Boards_')


class BrandKits(Base):
    __tablename__ = 'BrandKits'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKits_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKits_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandKits_fk2'),
        PrimaryKeyConstraint('RecId', name='BrandKits_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Name = mapped_column(String(255), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    IsPrimary = mapped_column(Boolean, server_default=text('false'))
    Vision = mapped_column(Text)
    Mission = mapped_column(Text)
    SourceUrl = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    OrganizationName = mapped_column(String(150))
    OrganizationDescription = mapped_column(Text)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandKits')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandKits_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandKits')
    BrandKitFavicons: Mapped[List['BrandKitFavicons']] = relationship('BrandKitFavicons', uselist=True, back_populates='BrandKits_')
    BrandKitLogos: Mapped[List['BrandKitLogos']] = relationship('BrandKitLogos', uselist=True, back_populates='BrandKits_')
    BrandkitColors: Mapped[List['BrandkitColors']] = relationship('BrandkitColors', uselist=True, back_populates='BrandKits_')
    BrandkitFonts: Mapped[List['BrandkitFonts']] = relationship('BrandkitFonts', uselist=True, back_populates='BrandKits_')
    BrandkitReferences: Mapped[List['BrandkitReferences']] = relationship('BrandkitReferences', uselist=True, back_populates='BrandKits_')
    BrandproductServices: Mapped[List['BrandproductServices']] = relationship('BrandproductServices', uselist=True, back_populates='BrandKits_')


class CampaignGroup(Base):
    __tablename__ = 'CampaignGroup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignGroup_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignGroup_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignGroup_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignGroup_pk'),
        UniqueConstraint('CampaignGroupId', name='CampaignGroup_CampaignGroupId_key'),
        UniqueConstraint('GroupName', name='CampaignGroup_GroupName_key')
    )

    CampaignGroupId = mapped_column(String(20), nullable=False, server_default=text("('CGI-'::text || (nextval('campaigngroupid_id_seq'::regclass))::text)"))
    GroupName = mapped_column(String(300), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignGroup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignGroup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignGroup')
    Campaigns: Mapped[List['Campaigns']] = relationship('Campaigns', uselist=True, back_populates='CampaignGroup1')


class CampaignSettings(Base):
    __tablename__ = 'CampaignSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignSettings_fk1'),
        ForeignKeyConstraint(['DefaultCampaignLanguage'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='CampaignSettings_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignSettings_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignSettings_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignSettings_pk')
    )

    ThrottleUOM = mapped_column(Enum('Second', 'PerMinute', name='throttleuom'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DefaultCampaignLanguage = mapped_column(String(20))
    DefaultTimeZone = mapped_column(String(90))
    DefaultSenderName = mapped_column(String(100))
    DefaultEmailFrom = mapped_column(String(255))
    DefaultSMSFrom = mapped_column(String(100))
    DefaultWhatsAppNumber = mapped_column(String(50))
    CampaignFooterTEXT = mapped_column(Text)
    UnsubscribeURL = mapped_column(String(255))
    AllowUnsubscribeOverride = mapped_column(Boolean, server_default=text('false'))
    DailySendLimit = mapped_column(Integer)
    ThrottleRate = mapped_column(Integer)
    RetryFailedMessages = mapped_column(Boolean, server_default=text('true'))
    RetryInterval = mapped_column(Integer)
    RetryAttempts = mapped_column(Integer)
    AutoPauseOnBounceRateThreshold = mapped_column(Numeric(5, 2))
    DefaultCampaignTags = mapped_column(Text)
    DefaultCampaignCategory = mapped_column(String(100))
    SendOnBehalfOf = mapped_column(String(100))
    SMSMessageLengthLimit = mapped_column(Integer)
    TrackingEnabled = mapped_column(Boolean, server_default=text('true'))
    UTMParametersDefault = mapped_column(Text)
    ComplianceBannerEnabled = mapped_column(Boolean, server_default=text('false'))
    ChannelsEnabled = mapped_column(Boolean, server_default=text('true'))
    EnableAI = mapped_column(Boolean, server_default=text('false'))
    AIModels = mapped_column('AIModels', Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignSettings')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='CampaignSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignSettings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignSettings')


class ChannelProviderKeys(Base):
    __tablename__ = 'ChannelProviderKeys'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChannelProviderKeys_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChannelProviderKeys_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ChannelProviderKeys_fk2'),
        PrimaryKeyConstraint('RecId', name='ChannelProviderKeys_pk')
    )

    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Inapp', name='channel'), nullable=False)
    ProviderCode = mapped_column(String(50), nullable=False)
    KeyName = mapped_column(String(100), nullable=False)
    DataType = mapped_column(Enum('String', 'BOOLEAN', 'INT', 'Url', 'Json', name='datatype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Label = mapped_column(String(100))
    IsRequired = mapped_column(Boolean, server_default=text('true'))
    DefaultValue = mapped_column(Text)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ChannelProviderKeys')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ChannelProviderKeys_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ChannelProviderKeys')


class ChannelThrottleLimits(Base):
    __tablename__ = 'ChannelThrottleLimits'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChannelThrottleLimits_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChannelThrottleLimits_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ChannelThrottleLimits_fk3'),
        PrimaryKeyConstraint('RecId', name='ChannelThrottleLimits_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Inapp', name='channel'), nullable=False)
    MaxMessages = mapped_column(Integer, nullable=False)
    TimeUnit = mapped_column(Enum('Minute', 'Hour', 'Day', name='timeunit'), nullable=False)
    WindowSize = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ChannelThrottleLimits')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ChannelThrottleLimits_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ChannelThrottleLimits')


class Channels(Base):
    __tablename__ = 'Channels'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Channels_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Channels_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Channels_fk2'),
        PrimaryKeyConstraint('RecId', name='Channels_pk'),
        UniqueConstraint('ChannelId', name='Channels_ChannelId_key')
    )

    ChannelId = mapped_column(String(20), nullable=False, server_default=text("('CH-'::text || (nextval('channelid_id_seq'::regclass))::text)"))
    ChannelName = mapped_column(String(100), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    IconUrl = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Channels')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Channels_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Channels')


class ChatbotUsers(Base):
    __tablename__ = 'ChatbotUsers'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChatbotUsers_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ChatbotUsers_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ChatbotUsers_fk3'),
        PrimaryKeyConstraint('RecId', name='ChatbotUsers_pk')
    )

    FirstName = mapped_column(String(250), nullable=False)
    LastName = mapped_column(String(250), nullable=False)
    Gender = mapped_column(Enum('Male', 'Female', 'Others', 'NotSpecified ', name='gender'), nullable=False)
    EmailId = mapped_column(String(300), nullable=False)
    PhoneNumber = mapped_column(String(20), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ModifiedDatetime = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ChatbotUsers')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ChatbotUsers_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ChatbotUsers')


class Companies(Base):
    __tablename__ = 'Companies'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Companies_fk3'),
        ForeignKeyConstraint(['Currency'], ['GlobalCurrencies.CurrencyCode'], onupdate='CASCADE', name='Companies_fk1'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='Companies_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Companies_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Companies_fk5'),
        PrimaryKeyConstraint('RecId', name='Companies_pk')
    )

    Name = mapped_column(String(255), nullable=False)
    BusinessType = mapped_column(Enum('Customer', 'Partner', 'Reseller', 'Prospect', name='businesstype'), nullable=False)
    Status = mapped_column(Enum('Active', 'Inactive', 'Converted', 'Disqualified', name='companystatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Industry = mapped_column(String(100))
    Industries = mapped_column(JSONB)
    Email = mapped_column(String(255))
    Phone = mapped_column(String(50))
    Website = mapped_column(String(255))
    Size = mapped_column(String(50))
    Subscribed = mapped_column(Boolean, server_default=text('false'))
    Currency = mapped_column(String(30))
    Language = mapped_column(String(10))
    HeadquartersCountry = mapped_column(String(100))
    Address = mapped_column(Text)
    ParentCompanyId = mapped_column(Integer)
    LogoUrl = mapped_column(Text)
    FaviconUrl = mapped_column(Text)
    LeadScore = mapped_column(Integer, server_default=text('0'))
    Source = mapped_column(String(100))
    Tags = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Companies')
    GlobalCurrencies_: Mapped[Optional['GlobalCurrencies']] = relationship('GlobalCurrencies', back_populates='Companies')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='Companies')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Companies_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Companies')
    CompaniesProductServices: Mapped[List['CompaniesProductServices']] = relationship('CompaniesProductServices', uselist=True, back_populates='Companies_')
    CompanyAddress: Mapped[List['CompanyAddress']] = relationship('CompanyAddress', uselist=True, back_populates='Companies_')
    CompanyContacts: Mapped[List['CompanyContacts']] = relationship('CompanyContacts', uselist=True, back_populates='Companies_')
    CompanySociallinks: Mapped[List['CompanySociallinks']] = relationship('CompanySociallinks', uselist=True, back_populates='Companies_')


class ContactGroup(Base):
    __tablename__ = 'ContactGroup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactGroup_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactGroup_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactGroup_fk2'),
        PrimaryKeyConstraint('RecId', name='ContactGroup_pk'),
        UniqueConstraint('ContactGroupId', name='ContactGroup_ContactGroupId_key')
    )

    ContactGroupId = mapped_column(String(30), nullable=False, server_default=text("('CG-'::text || (nextval('contactgroupid_id_seq'::regclass))::text)"))
    GroupName = mapped_column(String(250), nullable=False)
    ContactGroupStatus = mapped_column(Enum('Active', 'In-Active', name='contactgroupstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactGroup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactGroup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactGroup')


class ContactLinks(Base):
    __tablename__ = 'ContactLinks'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactLinks_fk1'),
        ForeignKeyConstraint(['MediaCode'], ['SocialMediaPlatforms.RecId'], onupdate='CASCADE', name='ContactLinks_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactLinks_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactLinks_fk3'),
        PrimaryKeyConstraint('RecId', name='ContactLinks_pk')
    )

    MediaCode = mapped_column(Integer, nullable=False)
    MediaName = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    MediaUrl = mapped_column(Text)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactLinks')
    SocialMediaPlatforms_: Mapped['SocialMediaPlatforms'] = relationship('SocialMediaPlatforms', back_populates='ContactLinks')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactLinks_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactLinks')


class Contacts(Base):
    __tablename__ = 'Contacts'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Contacts_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Contacts_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Contacts_fk3'),
        PrimaryKeyConstraint('RecId', name='Contacts_pk'),
        UniqueConstraint('ContactId', name='Contacts_ContactId_key'),
        UniqueConstraint('Email', name='Contacts_Email_key')
    )

    ContactId = mapped_column(String(20), nullable=False, server_default=text("('CONT-'::text || (nextval('contactid_id_seq'::regclass))::text)"))
    Firstname = mapped_column(String(250), nullable=False)
    Lastname = mapped_column(String(250), nullable=False)
    Email = mapped_column(String(120), nullable=False)
    Phonenumber = mapped_column(String(20), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Tags = mapped_column(String(300))
    ContactGroupId = mapped_column(String(30))
    Status = mapped_column(Enum('Active', 'In-Active', 'OnHold', name='contactstatus'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Gender = mapped_column(Enum('Male', 'Female', 'Others', 'NotSpecified ', name='gender'))
    AlternateEmail = mapped_column(String(300))
    AlternateMobileNumber = mapped_column(String(20))
    DateOfBirth = mapped_column(Date)
    LeadStatus = mapped_column(Enum('Created', 'Contracted', 'Engaged', 'Qualified', 'Un-Qualified', 'Converted', 'In-Active', 'Do-Not-Contact', name='leadstatus'))
    DNS = mapped_column(Boolean)
    AccountOwner = mapped_column(String(250))
    PrefferedModeOfContact = mapped_column(String(250))
    DoNotDisturb = mapped_column(Boolean)
    MiddleName = mapped_column(String(250))
    Score = mapped_column(String(50))
    LeadType = mapped_column(Enum('Lead', 'Prospect', 'Partner', 'Influencer', 'Associate', 'Employee', 'Consultant', name='contacttype'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Contacts')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Contacts_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Contacts')
    ABTesting: Mapped[List['ABTesting']] = relationship('ABTesting', uselist=True, back_populates='Contacts_')
    Associations: Mapped[List['Associations']] = relationship('Associations', uselist=True, back_populates='Contacts_')
    ContactAddreses: Mapped[List['ContactAddreses']] = relationship('ContactAddreses', uselist=True, back_populates='Contacts_')
    ContactBusinessCard: Mapped[List['ContactBusinessCard']] = relationship('ContactBusinessCard', uselist=True, back_populates='Contacts_')
    ContactChannelMapping: Mapped[List['ContactChannelMapping']] = relationship('ContactChannelMapping', uselist=True, back_populates='Contacts_')
    ContactNotes: Mapped[List['ContactNotes']] = relationship('ContactNotes', uselist=True, back_populates='Contacts_')
    ContactPreferences: Mapped[List['ContactPreferences']] = relationship('ContactPreferences', uselist=True, back_populates='Contacts_')
    ContactProfilePicture: Mapped[List['ContactProfilePicture']] = relationship('ContactProfilePicture', uselist=True, back_populates='Contacts_')
    Demographic: Mapped[List['Demographic']] = relationship('Demographic', uselist=True, back_populates='Contacts_')
    PeopleListValue: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, foreign_keys='[PeopleListValue.ContactId]', back_populates='Contacts_')
    PeopleListValue_: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, foreign_keys='[PeopleListValue.ContactId]', back_populates='Contacts1')
    PeopleListValue1: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, foreign_keys='[PeopleListValue.Email]', back_populates='Contacts2')
    BroadcastLog: Mapped[List['BroadcastLog']] = relationship('BroadcastLog', uselist=True, back_populates='Contacts_')
    CampaignTargets: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, back_populates='Contacts_')


class CustomeFieldGroup(Base):
    __tablename__ = 'CustomeFieldGroup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomefieldGroup_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomefieldGroup_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CustomefieldGroup_fk2'),
        PrimaryKeyConstraint('RecId', name='CustomefieldGroup_pk'),
        UniqueConstraint('GroupId', name='CustomeFieldGroup_GroupId_key')
    )

    GroupId = mapped_column(String(20), nullable=False, server_default=text("('CFG-'::text || (nextval('groupid_id_seq'::regclass))::text)"))
    GroupName = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CustomeFieldGroup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CustomeFieldGroup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CustomeFieldGroup')
    CustomFields: Mapped[List['CustomFields']] = relationship('CustomFields', uselist=True, back_populates='CustomeFieldGroup_')


class DataImportTaskLogs(Base):
    __tablename__ = 'DataImportTaskLogs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], name='DataImportTaskLog_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DataImportTaskLog_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='DataImportTaskLog_fk2'),
        PrimaryKeyConstraint('RecId', name='DataImportTaskLog_pk'),
        UniqueConstraint('TaskId', name='DataImportTaskLogs_TaskId_key')
    )

    TaskId = mapped_column(String(20), nullable=False, server_default=text("('TI-'::text || (nextval('dataimporttasklogs_id_seq'::regclass))::text)"))
    FileName = mapped_column(String(30), nullable=False)
    ImportDate = mapped_column(DateTime, nullable=False)
    BulkInsertionStatus = mapped_column(Enum('Created', 'Inprogress', 'Completed', 'Error', name='bulkinsertionstatus'), nullable=False)
    CustomFieldEntity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False)
    EffectiveTo = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    RecordsProcessed = mapped_column(Integer)
    RecordsInserted = mapped_column(Integer)
    RecordsUpdated = mapped_column(Integer)
    RecordsFailed = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DataImportTaskLogs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DataImportTaskLogs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='DataImportTaskLogs')
    DataImportErrorLogs: Mapped[List['DataImportErrorLogs']] = relationship('DataImportErrorLogs', uselist=True, back_populates='DataImportTaskLogs_')


class Departments(Base):
    __tablename__ = 'Departments'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Departments_fk2'),
        ForeignKeyConstraint(['HeadUserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Departments_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Departments_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Departments_fk4'),
        PrimaryKeyConstraint('RecId', name='Departments_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Name = mapped_column(String(100), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Code = mapped_column(String(50))
    Description = mapped_column(Text)
    HeadUserId = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Status = mapped_column(Boolean)
    ParentDepartmentId = mapped_column(Integer)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Departments')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[HeadUserId, OrganizationId], back_populates='Departments_')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Departments1')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Departments')


class EmailTemplate(Base):
    __tablename__ = 'EmailTemplate'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='EmailTemplate_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='EmailTemplate_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='EmailTemplate_fk2'),
        PrimaryKeyConstraint('RecId', name='EmailTemplate_pk'),
        Index('TemplateId_index', 'TemplateId', 'OrganizationId', unique=True)
    )

    TemplateArea = mapped_column(Enum('Campaigs', 'Automations', 'Contacts', 'KanbanNotification', 'KanbanTemplate', 'Board', name='templatearea'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    TemplateName = mapped_column(String(255))
    TemplateId = mapped_column(String(40))
    Subject = mapped_column(String(255))
    CC = mapped_column(String(255))
    BCC = mapped_column(String(255))
    Content = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='EmailTemplate')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='EmailTemplate_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='EmailTemplate')
    OrgNotificationPreferences: Mapped[List['OrgNotificationPreferences']] = relationship('OrgNotificationPreferences', uselist=True, back_populates='EmailTemplate1')
    UserRemainders: Mapped[List['UserRemainders']] = relationship('UserRemainders', uselist=True, back_populates='EmailTemplate_')


class EmailTemplateMedia(Base):
    __tablename__ = 'EmailTemplateMedia'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='EmailTemplateMedia_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='EmailTemplateMedia_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='EEmailTemplateMedia_fk3'),
        PrimaryKeyConstraint('RecId', name='EmailTemplateMedia_pk'),
        UniqueConstraint('EmailTemplateId', name='EmailTemplateMedia_EmailTemplateId_key')
    )

    EmailTemplateId = mapped_column(String(20), nullable=False, server_default=text("('ETI-'::text || (nextval('emailtemplateid_id_seq'::regclass))::text)"))
    Name = mapped_column(String(250), nullable=False)
    TemplateType = mapped_column(Enum('Email', 'Campaign', 'Automations', name='emailtemplatetype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    IsDefault = mapped_column(Boolean, server_default=text('false'))
    Tags = mapped_column(String(20))
    Thumbnail = mapped_column(Text)
    Content = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='EmailTemplateMedia')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='EmailTemplateMedia_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='EmailTemplateMedia')


class FieldGroup(Base):
    __tablename__ = 'FieldGroup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='FieldGroup_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='FieldGroup_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='FieldGroup_fk3'),
        PrimaryKeyConstraint('RecId', name='FieldGroup_pk'),
        UniqueConstraint('FieldGroupId', name='FieldGroup_FieldGroupId_key'),
        UniqueConstraint('GroupName', name='FieldGroup_GroupName_key')
    )

    FieldGroupId = mapped_column(String(20), nullable=False, server_default=text("('FG-'::text || (nextval('fieldgroupid_id_seq'::regclass))::text)"))
    GroupName = mapped_column(String(120), nullable=False)
    Area = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(500))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='FieldGroup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='FieldGroup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='FieldGroup')
    FieldConfigurations: Mapped[List['FieldConfigurations']] = relationship('FieldConfigurations', uselist=True, back_populates='FieldGroup_')


class GoalSetup(Base):
    __tablename__ = 'GoalSetup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='GoalSetup_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='GoalSetup_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='GoalSetup_fk2'),
        PrimaryKeyConstraint('RecId', name='GoalSetup_pk'),
        UniqueConstraint('SetupId', name='GoalSetup_SetupId_key')
    )

    SetupId = mapped_column(String(20), nullable=False, server_default=text("('GS-'::text || nextval('setupid_id_seq'::regclass))"))
    Name = mapped_column(String(250), nullable=False)
    Expression = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Unit = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='GoalSetup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='GoalSetup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='GoalSetup')


class KanbanSettings(Base):
    __tablename__ = 'KanbanSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='KanbanSettings_fk3'),
        ForeignKeyConstraint(['DecimalSeperator'], ['Locale.Code'], onupdate='CASCADE', name='ApplicationSettings_fk7'),
        ForeignKeyConstraint(['DefaultCurrency'], ['GlobalCurrencies.CurrencyCode'], onupdate='CASCADE', name='KanbanSettings_fk2'),
        ForeignKeyConstraint(['DefaultLanguageId'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='KanbanSettings_fk1'),
        ForeignKeyConstraint(['DefaultTimeZone'], ['Timezones.TimezoneId'], onupdate='CASCADE', name='KanbanSettings_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='KanbanSettings_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='KanbanSettings_fk5'),
        PrimaryKeyConstraint('RecId', name='KanbanSettings_pk')
    )

    DefaultTimeZone = mapped_column(String(90), nullable=False)
    DefaultDateFormat = mapped_column(String(50), nullable=False)
    DefaultAccountType = mapped_column(Enum('Public', 'Private', name='accounttype'), nullable=False)
    DefaultUserRole = mapped_column(Enum('Viewer', 'Member', 'Admin', 'Manager', name='userrole'), nullable=False)
    FirstDayOfWeek = mapped_column(Enum('Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', name='firstdayofweek'), nullable=False)
    ThemeDirection = mapped_column(Enum('LTR', 'RTL', name='themedirection'), nullable=False)
    DefaultNotificationType = mapped_column(Enum('InApp', 'Email', 'SMS', name='notificationtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DecimalSeperator = mapped_column(String(20), nullable=False)
    DefaultTimeZoneValue = mapped_column(String(50), nullable=False)
    DefaultLanguageId = mapped_column(String(20))
    DefaultCurrency = mapped_column(String(30))
    SessionTimeout = mapped_column(Integer)
    ThemeColor = mapped_column(String(20))
    EnableTwoFactorAuth = mapped_column(Boolean, server_default=text('false'))
    AllowDomains = mapped_column(String(500))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ShowAnalyticsOnList = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='KanbanSettings')
    Locale_: Mapped['Locale'] = relationship('Locale', back_populates='KanbanSettings')
    GlobalCurrencies_: Mapped[Optional['GlobalCurrencies']] = relationship('GlobalCurrencies', back_populates='KanbanSettings')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='KanbanSettings')
    Timezones_: Mapped['Timezones'] = relationship('Timezones', back_populates='KanbanSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='KanbanSettings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='KanbanSettings')


class KnowledgeBaseDocuments(Base):
    __tablename__ = 'KnowledgeBaseDocuments'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='KnowledgeBaseDocuments_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='KnowledgeBaseDocuments_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='KnowledgeBaseDocuments_fk3'),
        PrimaryKeyConstraint('RecId', name='KnowledgeBaseDocuments_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FilePath = mapped_column(Text)
    FileUrl = mapped_column(Text)
    FileName = mapped_column(String(150))
    FileSize = mapped_column(Integer)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='KnowledgeBaseDocuments')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='KnowledgeBaseDocuments_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='KnowledgeBaseDocuments')


class MessageChannels(Base):
    __tablename__ = 'MessageChannels'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MessageChannels_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MessageChannels_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='MessageChannels_fk3'),
        PrimaryKeyConstraint('RecId', name='MessageChannels_pk'),
        UniqueConstraint('Code', name='MessageChannels_Code_key')
    )

    Code = mapped_column(String(50), nullable=False)
    Name = mapped_column(String(100), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    Description = mapped_column(Text)
    IconUrl = mapped_column(String(255))
    SupportsAttachments = mapped_column(Boolean, server_default=text('false'))
    SupportsTemplates = mapped_column(Boolean, server_default=text('false'))
    MaxCharacters = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='MessageChannels')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='MessageChannels_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='MessageChannels')


class MessagingChannelProviders(Base):
    __tablename__ = 'MessagingChannelProviders'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MessagingChannelProviders_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MessagingChannelProviders_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='MessagingChannelProviders_fk2'),
        PrimaryKeyConstraint('RecId', name='MessagingChannelProviders_pk')
    )

    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Inapp', name='channel'), nullable=False)
    Name = mapped_column(String(100), nullable=False)
    Status = mapped_column(Enum('Active', 'InActive', name='providerstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Website = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='MessagingChannelProviders')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='MessagingChannelProviders_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='MessagingChannelProviders')


class MetricCatalog(Base):
    __tablename__ = 'MetricCatalog'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MetricCatalog_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='MetricCatalog_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='MetricCatalog_fk2'),
        PrimaryKeyConstraint('RecId', name='MetricCatalog_pk'),
        UniqueConstraint('MetricCatalogId', name='MetricCatalog_MetricCatalogId_key')
    )

    MetricCatalogId = mapped_column(String(20), nullable=False, server_default=text("('CTID-'::text || nextval('metriccatalogid_id_seq'::regclass))"))
    Key = mapped_column(Text, nullable=False)
    Label = mapped_column(Text, nullable=False)
    AllowedDims = mapped_column(JSONB, nullable=False, server_default=text('\'["campaign", "channel", "variant", "link", "segment"]\'::jsonb'))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Unit = mapped_column(Text)
    Conditions = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='MetricCatalog')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='MetricCatalog_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='MetricCatalog')
    CampaignGoals: Mapped[List['CampaignGoals']] = relationship('CampaignGoals', uselist=True, back_populates='MetricCatalog_')


class Notifications(Base):
    __tablename__ = 'Notifications'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk3'),
        ForeignKeyConstraint(['NotificationType'], ['NotificationTypes.NotificationTypeId'], onupdate='CASCADE', name='Notifications_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Notifications_fk4'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Notifications_fk0'),
        PrimaryKeyConstraint('RecId', name='Notifications_pk')
    )

    NotificationType = mapped_column(String(20), nullable=False)
    NotificationStatus = mapped_column(Enum('Pending', 'Sent', 'In-progress', 'Delivered', 'Read', 'Queued', 'Error', 'Warning', 'Info', name='notificationstatus'), nullable=False)
    BatchJobStatus = mapped_column(Enum('Completed', 'InProgress', 'Scheduled', 'Error', 'Aborted', name='batchjobstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    NotificationName = mapped_column(String(220))
    NotificationMessage = mapped_column(Text)
    UserId = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    Read = mapped_column(Boolean, server_default=text('true'))
    Purpose = mapped_column(String(120))
    PurposeValue = mapped_column(Text)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Notifications')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Notifications_')
    NotificationTypes_: Mapped['NotificationTypes'] = relationship('NotificationTypes', back_populates='Notifications')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Notifications')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='Notifications1')


class OrgAIModelConfig(Base):
    __tablename__ = 'OrgAIModelConfig'
    __table_args__ = (
        ForeignKeyConstraint(['AIModelFeature'], ['GlobalAIFeatureModel.RecId'], onupdate='CASCADE', name='OrgAIModelConfig_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgAIModelConfig_fk3'),
        ForeignKeyConstraint(['ModelId'], ['GlobalAIModels.RecId'], onupdate='CASCADE', name='OrgAIModelConfig_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgAIModelConfig_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgAIModelConfig_fk4'),
        PrimaryKeyConstraint('RecId', name='OrgAIModelConfig_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    OrgAIModelId = mapped_column(String(20), server_default=text("('AIFE'::text || (nextval('orgaimodelconfig_id_seq'::regclass))::text)"))
    Payload = mapped_column(JSONB)
    AIModelFeature = mapped_column(Integer)
    IsActive = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    ModelId = mapped_column(Integer)

    GlobalAIFeatureModel_: Mapped[Optional['GlobalAIFeatureModel']] = relationship('GlobalAIFeatureModel', back_populates='OrgAIModelConfig')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgAIModelConfig')
    GlobalAIModels_: Mapped[Optional['GlobalAIModels']] = relationship('GlobalAIModels', back_populates='OrgAIModelConfig')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgAIModelConfig_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgAIModelConfig')


class OrgCustomTemplate(Base):
    __tablename__ = 'OrgCustomTemplate'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgCustomTemplate_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgCustomTemplate_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgCustomTemplate_fk2'),
        PrimaryKeyConstraint('RecId', name='OrgCustomTemplate_pk'),
        UniqueConstraint('TemplateAreaId', name='OrgCustomTemplate_TemplateAreaId_key')
    )

    TemplateAreaId = mapped_column(String(20), nullable=False, server_default=text("('TAI-'::text || (nextval('templateareaid_id_seq'::regclass))::text)"))
    AreaName = mapped_column(String(300), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Icon = mapped_column(LargeBinary)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgCustomTemplate')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgCustomTemplate_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgCustomTemplate')


class OrgDocs(Base):
    __tablename__ = 'OrgDocs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgDocs_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgDocs_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgDocs_fk3'),
        PrimaryKeyConstraint('RecId', name='OrgDocs_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FilePath = mapped_column(Text)
    FileUrl = mapped_column(Text)
    FileName = mapped_column(String(150))
    FileSize = mapped_column(Integer)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgDocs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgDocs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgDocs')


class OrgDocumentFileTypes(Base):
    __tablename__ = 'OrgDocumentFileTypes'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgDocumentFileTypes_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgDocumentFileTypes_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgDocumentFileTypes_fk3'),
        PrimaryKeyConstraint('RecId', name='OrgDocumentFileTypes_pk'),
        UniqueConstraint('OrgDocumentFileId', name='OrgDocumentFileTypes_OrgDocumentFileId_key'),
        Index('DocumentFile_FileExtension_index', 'FileExtension', 'OrganizationId', unique=True),
        Index('DocumentFile_FileTypes_index', 'FileTypes', 'OrganizationId', unique=True)
    )

    OrgDocumentFileId = mapped_column(String(20), nullable=False, server_default=text("('ODF-'::text || (nextval('orgdocumentfileid_seq'::regclass))::text)"))
    FileTypes = mapped_column(String(20), nullable=False)
    FileExtension = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    NativelyWebRendarable = mapped_column(Boolean, server_default=text('true'))
    ModifiedDatetime = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgDocumentFileTypes')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgDocumentFileTypes_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgDocumentFileTypes')


class OrgTemplateStatus(Base):
    __tablename__ = 'OrgTemplateStatus'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgTemplateStatus_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgTemplateStatus_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgTemplateStatus_fk3'),
        PrimaryKeyConstraint('RecId', name='OrgTemplateStatus_pk'),
        UniqueConstraint('TemplateStatusId', name='OrgTemplateStatus_OrgTemplateAreaId_key')
    )

    TemplateStatusId = mapped_column(String(20), nullable=False, server_default=text("('TST-'::text || nextval('orgtemplateareaid_id_seq'::regclass))"))
    StatusName = mapped_column(String(400), nullable=False)
    AreaId = mapped_column(Integer, nullable=False)
    TemplateShelfOrgId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    StatusDescription = mapped_column(Text)
    PreviousSteps = mapped_column(Text)
    IsDeletable = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgTemplateStatus')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgTemplateStatus_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgTemplateStatus')


class OrganizationAddresses(Base):
    __tablename__ = 'OrganizationAddresses'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='OrganizationAddresses_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationAddresses_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationAddresses_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationAddresses_fk4'),
        ForeignKeyConstraint(['State', 'Country'], ['States.StateId', 'States.Country'], onupdate='CASCADE', name='OrganizationAddresses_fk0'),
        PrimaryKeyConstraint('RecId', name='OrganizationAddresses_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Type = mapped_column(String(50), nullable=False)
    Name = mapped_column(String(255))
    AddrLine1 = mapped_column(String(255))
    AddrLine2 = mapped_column(String(255))
    City = mapped_column(String(100))
    State = mapped_column(String(90))
    PostalCode = mapped_column(String(20))
    Country = mapped_column(String(30))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    Countries_: Mapped[Optional['Countries']] = relationship('Countries', back_populates='OrganizationAddresses')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationAddresses')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationAddresses_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrganizationAddresses')
    States_: Mapped[Optional['States']] = relationship('States', back_populates='OrganizationAddresses')


class OrganizationChannelProviderConfig(Base):
    __tablename__ = 'OrganizationChannelProviderConfig'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationChannelProviderConfig_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationChannelProviderConfig_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationChannelProviderConfig_fk2'),
        PrimaryKeyConstraint('RecId', name='OrganizationChannelProviderConfig_pk')
    )

    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Inapp', name='channel'), nullable=False)
    ProviderCode = mapped_column(String(50), nullable=False)
    KeyName = mapped_column(String(100), nullable=False)
    KeyValue = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationChannelProviderConfig')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationChannelProviderConfig_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='OrganizationChannelProviderConfig')
    OrgChannelProviderLogs: Mapped[List['OrgChannelProviderLogs']] = relationship('OrgChannelProviderLogs', uselist=True, back_populates='OrganizationChannelProviderConfig_')


class OrganizationContacts(Base):
    __tablename__ = 'OrganizationContacts'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationContacts_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationContacts_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationContacts_fk4'),
        PrimaryKeyConstraint('RecId', name='OrganizationContacts_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Type = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Name = mapped_column(String(255))
    Email = mapped_column(String(255))
    Phone = mapped_column(String(50))
    JobTitle = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationContacts')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationContacts_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrganizationContacts')
    BrandproductServices: Mapped[List['BrandproductServices']] = relationship('BrandproductServices', uselist=True, back_populates='OrganizationContacts_')


class OrganizationLogo(Base):
    __tablename__ = 'OrganizationLogo'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationLogo_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationLogo_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationLogo_fk2'),
        PrimaryKeyConstraint('RecId', name='OrganizationLogo_pk'),
        UniqueConstraint('OrganizationLogoId', name='OrganizationLogo_OrganizationLogoId_key')
    )

    OrganizationLogoId = mapped_column(String(20), nullable=False, server_default=text("('OL-'::text || (nextval('organizationlogoid_id_seq'::regclass))::text)"))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Logo = mapped_column(LargeBinary)
    ImageType = mapped_column(String(100))
    DarkLogo = mapped_column(LargeBinary)
    Favicon = mapped_column(LargeBinary)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationLogo')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationLogo_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrganizationLogo')


class OrganizationPreferences(Base):
    __tablename__ = 'OrganizationPreferences'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationPreferences_fk3'),
        ForeignKeyConstraint(['DecimalSeperator'], ['Locale.Code'], onupdate='CASCADE', name='OrganizationPreferences_fk6'),
        ForeignKeyConstraint(['DefaultCurrency'], ['GlobalCurrencies.CurrencyCode'], onupdate='CASCADE', name='OrganizationPreferences_fk2'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='OrganizationPreferences_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationPreferences_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationPreferences_fk5'),
        ForeignKeyConstraint(['TimeZone'], ['Timezones.TimezoneId'], onupdate='CASCADE', name='OrganizationPreferences_fk0'),
        PrimaryKeyConstraint('RecId', name='OrganizationPreferences_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Theme = mapped_column(String(50))
    DateFormat = mapped_column(String(50))
    TimeZone = mapped_column(String(90))
    Language = mapped_column(String(20))
    DashboardLayout = mapped_column(String(50))
    EnableMultiCurrency = mapped_column(Boolean, server_default=text('false'))
    DefaultCurrency = mapped_column(String(30))
    AllowThirdPartyIntegrations = mapped_column(Boolean, server_default=text('true'))
    Security2FAEnabled = mapped_column(Boolean, server_default=text('false'))
    SecurityPasswordExpiryDays = mapped_column(Boolean)
    ShowWelcomeTour = mapped_column(Boolean, server_default=text('true'))
    AutoArchiveInactiveUsersDays = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    BusinessType = mapped_column(Enum('B2B', 'B2C', 'BOTH', name='orgbusinesstype'))
    TimeZoneValues = mapped_column(Integer)
    DecimalSeperator = mapped_column(String(20))
    ThemeColor = mapped_column(String(20))
    SecondaryColor = mapped_column(String(200))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationPreferences')
    Locale_: Mapped[Optional['Locale']] = relationship('Locale', back_populates='OrganizationPreferences')
    GlobalCurrencies_: Mapped[Optional['GlobalCurrencies']] = relationship('GlobalCurrencies', back_populates='OrganizationPreferences')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='OrganizationPreferences')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationPreferences_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrganizationPreferences')
    Timezones_: Mapped[Optional['Timezones']] = relationship('Timezones', back_populates='OrganizationPreferences')


class OrganizationSocialLinks(Base):
    __tablename__ = 'OrganizationSocialLinks'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationSocialLinks_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrganizationSocialLinks_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrganizationSocialLinks_fk2'),
        ForeignKeyConstraint(['Platform'], ['SocialMediaPlatforms.RecId'], onupdate='CASCADE', name='OrganizationSocialLinks_fk3'),
        PrimaryKeyConstraint('RecId', name='OrganizationSocialLinks_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Platform = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Url = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrganizationSocialLinks')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrganizationSocialLinks_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrganizationSocialLinks')
    SocialMediaPlatforms_: Mapped['SocialMediaPlatforms'] = relationship('SocialMediaPlatforms', back_populates='OrganizationSocialLinks')


class PeopleList(Base):
    __tablename__ = 'PeopleList'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='PeopleList_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='PeopleList_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='PeopleList_fk2'),
        PrimaryKeyConstraint('RecId', name='PeopleList_pk'),
        UniqueConstraint('PeoplelistId', name='PeopleList_PeoplelistId_key')
    )

    PeoplelistId = mapped_column(String(20), nullable=False, server_default=text("('PL-'::text || (nextval('peoplelistid_id_seq'::regclass))::text)"))
    Name = mapped_column(String(100), nullable=False)
    Type = mapped_column(Enum('Static', 'Dynamic', name='peoplelisttype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(500))
    GeneratedQuery = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='PeopleList')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='PeopleList_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='PeopleList')
    PeopleListValue: Mapped[List['PeopleListValue']] = relationship('PeopleListValue', uselist=True, back_populates='PeopleList_')


class Roles(Base):
    __tablename__ = 'Roles'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Roles_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Roles_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Roles_fk2'),
        PrimaryKeyConstraint('RecId', name='Roles_pk'),
        UniqueConstraint('RoleId', name='Roles_RoleId_key'),
        Index('Roles_RoleId_index', 'RoleName', 'OrganizationId', unique=True)
    )

    RoleId = mapped_column(String(20), nullable=False, server_default=text("('ROL-'::text || (nextval('roleid_id_seq'::regclass))::text)"))
    RoleName = mapped_column(String(30), nullable=False)
    RoleType = mapped_column(Enum('SystemRole', 'CustomRole', name='roletype'), nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False)
    EffectiveTo = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(250))
    IsSysAdmin = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Roles')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Roles_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Roles')
    RolePrivileges: Mapped[List['RolePrivileges']] = relationship('RolePrivileges', uselist=True, back_populates='Roles_')
    UserRoleMappings: Mapped[List['UserRoleMappings']] = relationship('UserRoleMappings', uselist=True, back_populates='Roles_')


class SegmentationGroup(Base):
    __tablename__ = 'SegmentationGroup'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SegmentationGroup_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SegmentationGroup_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SegmentationGroup_fk2'),
        PrimaryKeyConstraint('RecId', name='SegmentationGroup_pk'),
        UniqueConstraint('SegmentationGroupId', name='SegmentationGroup_SegmentationGroupId_key')
    )

    SegmentationGroupId = mapped_column(String(40), nullable=False, server_default=text("('PRIV-'::text || (nextval('segmentationgroupid_id_seq'::regclass))::text)"))
    SegmentationGroupType = mapped_column(Enum('Static', 'Dynamic', name='segmentationgrouptype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    SegmentationGroupName = mapped_column(String(45))
    Description = mapped_column(String(300))
    Query = mapped_column(JSON)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SegmentationGroup')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SegmentationGroup_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='SegmentationGroup')


class ShorternUrls(Base):
    __tablename__ = 'ShorternUrls'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ShorternUrls_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ShorternUrls_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ShorternUrls_fk2'),
        PrimaryKeyConstraint('RecId', name='ShorternUrls_pk'),
        UniqueConstraint('Id', name='ShorternUrls_Id_key'),
        UniqueConstraint('Slug', name='ShorternUrls_Slug_key')
    )

    Id = mapped_column(String(20), nullable=False, server_default=text("('SCT-'::text || (nextval('shortern_seq'::regclass))::text)"))
    Slug = mapped_column(String(50), nullable=False)
    Url = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Comment = mapped_column(Text)
    Title = mapped_column(String(255))
    Description = mapped_column(Text)
    Image = mapped_column(Text)
    Type = mapped_column(String(50))
    Expiration = mapped_column(Date)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ShorternUrls')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ShorternUrls_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ShorternUrls')


class StorageProviders(Base):
    __tablename__ = 'StorageProviders'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='StorageProviders_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='StorageProviders_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='StorageProviders_fk4'),
        PrimaryKeyConstraint('RecId', name='StorageProviders_pk'),
        Index('StorageProviders_ProviderId_index', 'ProviderId', 'OrganizationId', unique=True)
    )

    ProviderId = mapped_column(String(20), nullable=False)
    ProviderName = mapped_column(String(220), nullable=False)
    StorageProviderType = mapped_column(Enum('DataBase', 'LocalStorage', 'AWSStorage', 'AzureBlob', name='storagetype'), nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False)
    EffectiveTo = mapped_column(DateTime, nullable=False)
    MaxFileSize = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    APIEndpoint = mapped_column(String(220))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='StorageProviders')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='StorageProviders_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='StorageProviders')
    OrgKnowledgeBaseEntries: Mapped[List['OrgKnowledgeBaseEntries']] = relationship('OrgKnowledgeBaseEntries', uselist=True, back_populates='StorageProviders_')
    CampaignKnowledgeBase: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, back_populates='StorageProviders_')


class StorageSettings(Base):
    __tablename__ = 'StorageSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='StorageSettings_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='StorageSettings_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='StorageSettings_fk2'),
        PrimaryKeyConstraint('RecId', name='StorageSettings_pk'),
        UniqueConstraint('SettingId', name='StorageSettings_SettingId_key'),
        Index('StorageSettings_SettingId_index', 'SettingId', 'OrganizationId', unique=True)
    )

    SettingId = mapped_column(String(20), nullable=False, server_default=text("('SEI-'::text || (nextval('settingid_id_seq'::regclass))::text)"))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ProviderId = mapped_column(String(20))
    AccessKey = mapped_column(String(500))
    SecretKey = mapped_column(String(200))
    BucketName = mapped_column(String(220))
    AdditionalSettings = mapped_column(Text)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='StorageSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='StorageSettings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='StorageSettings')


class SupportTickets(Base):
    __tablename__ = 'SupportTickets'
    __table_args__ = (
        ForeignKeyConstraint(['AssignedToUserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SupportTickets_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SupportTickets_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SupportTickets_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SupportTickets_fk3'),
        PrimaryKeyConstraint('RecId', name='SupportTickets_pk')
    )

    Category = mapped_column(String(120), nullable=False)
    Requesterchannel = mapped_column(String(50), nullable=False)
    AssignedToUserId = mapped_column(String(120), nullable=False)
    DateCreated = mapped_column(DateTime, nullable=False)
    DateClosed = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    RequesterName = mapped_column(String(250))
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[AssignedToUserId, OrganizationId], back_populates='SupportTickets')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SupportTickets_')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SupportTickets1')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='SupportTickets')


class SurveyCategories(Base):
    __tablename__ = 'SurveyCategories'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyCategories_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyCategories_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SurveyCategories_fk2'),
        PrimaryKeyConstraint('RecId', name='SurveyCategories_pk'),
        UniqueConstraint('Name', name='SurveyCategories_Name_key')
    )

    Name = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    Description = mapped_column(String(300))
    IsGlobal = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SurveyCategories')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SurveyCategories_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='SurveyCategories')
    Surveys: Mapped[List['Surveys']] = relationship('Surveys', uselist=True, back_populates='SurveyCategories_')


class TagCategory(Base):
    __tablename__ = 'TagCategory'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TagCategory_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TagCategory_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='TagCategory_fk3'),
        PrimaryKeyConstraint('RecId', name='TagCategory_pk'),
        UniqueConstraint('TagCategoryId', name='TagCategory_TagCategoryId_key')
    )

    TagCategoryId = mapped_column(Text, nullable=False, server_default=text("('TC-'::text || (nextval('tagcategoryid_id_seq'::regclass))::text)"))
    Name = mapped_column(String(50), nullable=False)
    Area = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    EntityRecId = mapped_column(Integer)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='TagCategory')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='TagCategory_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='TagCategory')


class Tags(Base):
    __tablename__ = 'Tags'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Tags_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Tags_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Tags_fk3'),
        PrimaryKeyConstraint('RecId', name='Tags_pk'),
        UniqueConstraint('TagId', name='Tags_TagId_key'),
        UniqueConstraint('TagName', name='Tags_TagName_key')
    )

    TagId = mapped_column(Text, nullable=False, server_default=text("('TAG'::text || (nextval('tagid_id_seq'::regclass))::text)"))
    TagName = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    TagCategoryId = mapped_column(Text)
    TagColor = mapped_column(String(50))
    Status = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    EntityRecId = mapped_column(Integer)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Tags')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Tags_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Tags')


class TemplateShelfsOrg(Base):
    __tablename__ = 'TemplateShelfsOrg'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TemplateShelfsOrg_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TemplateShelfsOrg_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='TemplateShelfsOrg_fk3'),
        PrimaryKeyConstraint('RecId', name='TemplateShelfsOrg_pk'),
        UniqueConstraint('TemplateShelfOrgId', name='TemplateShelfsOrg_TemplateShelfOrgId_key')
    )

    TemplateShelfOrgId = mapped_column(String(20), nullable=False, server_default=text("('TSO-'::text || (nextval('templateshelforgid_seq'::regclass))::text)"))
    AreaId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ShelfName = mapped_column(String(250), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    OrderIndex = mapped_column(Integer)
    Color = mapped_column(String(50))
    IsDefault = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    WIPLimit = mapped_column(Integer, server_default=text('0'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='TemplateShelfsOrg')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='TemplateShelfsOrg_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='TemplateShelfsOrg')


class TemplateTaskFieldMappings(Base):
    __tablename__ = 'TemplateTaskFieldMappings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TemplateTaskFieldMappings_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TemplateTaskFieldMappings_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='TemplateTaskFieldMappings_fk4'),
        ForeignKeyConstraint(['TaskFieldId'], ['TaskConfigFields.RecId'], onupdate='CASCADE', name='TemplateTaskFieldMappings_fk1'),
        PrimaryKeyConstraint('RecId', name='TemplateTaskFieldMappings_pk'),
        UniqueConstraint('TemplateTaskFieldId', name='TemplateTaskFieldMappings_TemplateTaskFieldId_key')
    )

    TemplateTaskFieldId = mapped_column(String(20), nullable=False, server_default=text("('TTF-'::text || (nextval('templatetaskfieldid_id_seq'::regclass))::text)"))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Area = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'), nullable=False)
    TaskFieldId = mapped_column(Integer)
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    PlaceHolder = mapped_column(String(50))
    EntityRecId = mapped_column(Integer)
    IsMandatory = mapped_column(Boolean, server_default=text('false'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='TemplateTaskFieldMappings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='TemplateTaskFieldMappings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='TemplateTaskFieldMappings')
    TaskConfigFields_: Mapped[Optional['TaskConfigFields']] = relationship('TaskConfigFields', back_populates='TemplateTaskFieldMappings')


class UserGroups(Base):
    __tablename__ = 'UserGroups'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], name='UserGroups_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], name='UserGroups_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], name='UserGroups_fk2'),
        PrimaryKeyConstraint('RecId', name='UserGroups_pk')
    )

    GroupId = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    UserName = mapped_column(String(120))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserGroups')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserGroups_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserGroups')
    UserGroupMappings: Mapped[List['UserGroupMappings']] = relationship('UserGroupMappings', uselist=True, back_populates='UserGroups_')


class UserMangement(Base):
    __tablename__ = 'UserMangement'
    __table_args__ = (
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='UserMangement_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserMangement_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserMangement_fk4'),
        ForeignKeyConstraint(['State', 'Country'], ['States.StateId', 'States.Country'], onupdate='CASCADE', name='UserMangement_fk1'),
        PrimaryKeyConstraint('RecId', name='UserMangement_pk')
    )

    UserId = mapped_column(String(120), nullable=False)
    UserStatus = mapped_column(Enum('Created', 'SentInvitation', 'ResentInvitation', 'Registered', 'PasswordReset', 'PutOnHold', 'DisableUser', name='userstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Role = mapped_column(Text)
    DateAdded = mapped_column(Integer)
    FirstName = mapped_column(String(120))
    LastName = mapped_column(String(120))
    Gender = mapped_column(Enum('Male', 'Female', 'Others', 'NotSpecified ', name='gender'))
    DateOfBirth = mapped_column(Date)
    PhoneNumber = mapped_column(String(20))
    City = mapped_column(String(90))
    State = mapped_column(String(90))
    Country = mapped_column(String(30))
    Address = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    Countries_: Mapped[Optional['Countries']] = relationship('Countries', back_populates='UserMangement')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', back_populates='UserMangement')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserMangement')
    States_: Mapped[Optional['States']] = relationship('States', back_populates='UserMangement')


class UserProfilePics(Base):
    __tablename__ = 'UserProfilePics'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserProfilePics_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserProfilePics_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserProfilePics_fk3'),
        PrimaryKeyConstraint('RecId', name='UserProfilePics_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Filepath = mapped_column(Text)
    FileUrl = mapped_column(Text)
    FileName = mapped_column(String(150))
    FileSize = mapped_column(Integer)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserProfilePics')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserProfilePics_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserProfilePics')


class UserSettings(Base):
    __tablename__ = 'UserSettings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserSettings_fk3'),
        ForeignKeyConstraint(['DecimalSeperator'], ['Locale.Code'], onupdate='CASCADE', name='UserSettings_fk7'),
        ForeignKeyConstraint(['DefaultCurrency'], ['GlobalCurrencies.CurrencyCode'], onupdate='CASCADE', name='UserSettings_fk2'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='UserSettings_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserSettings_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserSettings_fk5'),
        ForeignKeyConstraint(['TimeZone'], ['Timezones.TimezoneId'], onupdate='CASCADE', name='UserSettings_fk0'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserSettings_fk6'),
        PrimaryKeyConstraint('RecId', name='UserSettings_pk'),
        Index('UserSetting_UserId_index', 'UserId', 'OrganizationId', unique=True)
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    UserId = mapped_column(String(120), nullable=False)
    ThemeColor = mapped_column(String(50))
    DateFormat = mapped_column(String(50))
    TimeZone = mapped_column(String(90))
    Language = mapped_column(String(20))
    DashboardLayout = mapped_column(String(50))
    EnableMultiCurrency = mapped_column(Boolean, server_default=text('false'))
    DefaultCurrency = mapped_column(String(30))
    Security2FAEnabled = mapped_column(Boolean, server_default=text('false'))
    SecurityPasswordExpiryDays = mapped_column(Boolean)
    ShowWelcomeTour = mapped_column(Boolean, server_default=text('true'))
    AutoArchiveInactiveUsersDays = mapped_column(Boolean, server_default=text('false'))
    ThemeDirection = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    BusinessType = mapped_column(Enum('B2B', 'B2C', 'BOTH', name='orgbusinesstype'))
    TimeZoneValues = mapped_column(Integer)
    DecimalSeperator = mapped_column(String(20))
    Theme = mapped_column(String(50))
    SecondaryColor = mapped_column(String(200))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserSettings')
    Locale_: Mapped[Optional['Locale']] = relationship('Locale', back_populates='UserSettings')
    GlobalCurrencies_: Mapped[Optional['GlobalCurrencies']] = relationship('GlobalCurrencies', back_populates='UserSettings')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='UserSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserSettings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserSettings')
    Timezones_: Mapped[Optional['Timezones']] = relationship('Timezones', back_populates='UserSettings')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='UserSettings1')


class WorkflowTemplateTable(Base):
    __tablename__ = 'WorkflowTemplateTable'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTemplateTable_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTemplateTable_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='WorkflowTemplateTable_fk2'),
        PrimaryKeyConstraint('RecId', name='WorkflowTemplateTable_pk'),
        Index('WorkflowId_index', 'WorkflowId', 'OrganizationId', unique=True)
    )

    WorkflowId = mapped_column(String(120), nullable=False)
    Name = mapped_column(String(25), nullable=False)
    FunctionalEntity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False)
    EffectiveTo = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    TemplateStatus = mapped_column(Enum('Draft', 'Active', 'InActive', name='policystatus'), nullable=False)
    Description = mapped_column(String(225))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    IstemValue = mapped_column(Boolean, server_default=text('false'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkflowTemplateTable')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkflowTemplateTable_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkflowTemplateTable')
    WorkFlowTrackingTable: Mapped[List['WorkFlowTrackingTable']] = relationship('WorkFlowTrackingTable', uselist=True, back_populates='WorkflowTemplateTable_')
    WorkflowTemplateLines: Mapped[List['WorkflowTemplateLines']] = relationship('WorkflowTemplateLines', uselist=True, back_populates='WorkflowTemplateTable_')


class WorkingTimeTemplateTable(Base):
    __tablename__ = 'WorkingTimeTemplateTable'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateTable_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateTable_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateTable_fk3'),
        ForeignKeyConstraint(['TimeZone'], ['Timezones.TimezoneId'], onupdate='CASCADE', name='WorkingTimeTemplateTable_fk0'),
        PrimaryKeyConstraint('RecId', name='WorkingTimeTemplateTable_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Name = mapped_column(String(120))
    Description = mapped_column(String(220))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    TimeZone = mapped_column(String(90))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkingTimeTemplateTable')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkingTimeTemplateTable_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkingTimeTemplateTable')
    Timezones_: Mapped[Optional['Timezones']] = relationship('Timezones', back_populates='WorkingTimeTemplateTable')
    WorkingTimeTemplateLines: Mapped[List['WorkingTimeTemplateLines']] = relationship('WorkingTimeTemplateLines', uselist=True, back_populates='WorkingTimeTemplateTable_')


class ABTesting(Base):
    __tablename__ = 'ABTesting'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], onupdate='CASCADE', name='ABTesting_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ABTesting_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ABTesting_fk1'),
        ForeignKeyConstraint(['NotificationType'], ['NotificationTypes.NotificationTypeId'], onupdate='CASCADE', name='ABTesting_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ABTesting_fk2'),
        PrimaryKeyConstraint('RecId', name='ABTesting_pk')
    )

    To = mapped_column(String(250), nullable=False)
    From = mapped_column(String(250), nullable=False)
    Status = mapped_column(Enum('Created', 'Bounce', 'Sent', 'Delivered', 'Opened', 'Clicked', 'SoftBounce', 'HardBounce', 'InvalidEmail', 'Deferred', 'Complaint', 'Unsubscribed', 'Blocked', 'Error', 'FirstOpened', name='emailstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ContactId = mapped_column(Integer, nullable=False)
    CampaignId = mapped_column(Integer)
    NotificationType = mapped_column(String(20))
    MessageId = mapped_column(String(20))
    Subject = mapped_column(Text)
    Content = mapped_column(String(120))
    CC = mapped_column(String(200))
    BCC = mapped_column(String(200))
    VersionType = mapped_column(String(150))
    Channel = mapped_column(String(250))
    Opened = mapped_column(Boolean)
    Actioned = mapped_column(Boolean)
    TargetCount = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ABTesting')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ABTesting')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ABTesting_')
    NotificationTypes_: Mapped[Optional['NotificationTypes']] = relationship('NotificationTypes', back_populates='ABTesting')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ABTesting')


class AIModelPricing(Base):
    __tablename__ = 'AIModelPricing'
    __table_args__ = (
        ForeignKeyConstraint(['AIModelId'], ['AIModels.RecId'], onupdate='CASCADE', name='AIModelPricing_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelPricing_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelPricing_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='AIModelPricing_fk4'),
        ForeignKeyConstraint(['TaskCode'], ['AIModelTasks.RecId'], onupdate='CASCADE', name='AIModelPricing_fk1'),
        PrimaryKeyConstraint('RecId', name='AIModelPricing_pk')
    )

    AIModelId = mapped_column(Integer, nullable=False)
    TaskCode = mapped_column(Integer, nullable=False)
    Unit = mapped_column(Enum('1ktokens', 'Call', 'Minute', 'Hour', name='unit'), nullable=False)
    UnitPrice = mapped_column(Numeric(10, 6), nullable=False)
    Currency = mapped_column(String(10), nullable=False)
    EffectiveFrom = mapped_column(Date, nullable=False)
    EffectiveTo = mapped_column(Date, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    AIModels_: Mapped['AIModels'] = relationship('AIModels', back_populates='AIModelPricing')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='AIModelPricing')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='AIModelPricing_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='AIModelPricing')
    AIModelTasks_: Mapped['AIModelTasks'] = relationship('AIModelTasks', back_populates='AIModelPricing')


class AIModelUsageLogs(Base):
    __tablename__ = 'AIModelUsageLogs'
    __table_args__ = (
        ForeignKeyConstraint(['AIModelId'], ['AIModels.RecId'], onupdate='CASCADE', name='AIModelUsageLogs_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelUsageLogs_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AIModelUsageLogs_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='AIModelUsageLogs_fk3'),
        PrimaryKeyConstraint('RecId', name='AIModelUsageLogs_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    AIModelId = mapped_column(Integer, nullable=False)
    TaskCode = mapped_column(String(100), nullable=False)
    Status = mapped_column(Enum('Success', 'Error', name='aimodelusagelogstatus'), nullable=False)
    UsedAt = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    InputTokens = mapped_column(Integer)
    OutputTokens = mapped_column(Integer)
    TotalCost = mapped_column(Numeric(10, 4))
    ResponseTimeMs = mapped_column(Integer)
    ErrorMessage = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    AIModels_: Mapped['AIModels'] = relationship('AIModels', back_populates='AIModelUsageLogs')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='AIModelUsageLogs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='AIModelUsageLogs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='AIModelUsageLogs')


class Associations(Base):
    __tablename__ = 'Associations'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='Associations_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Associations_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Associations_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Associations_fk3'),
        PrimaryKeyConstraint('RecId', name='Associations_pk'),
        UniqueConstraint('AssociationId', name='Associations_AssociationId_key')
    )

    AssociationId = mapped_column(String(20), nullable=False, server_default=text("('ASSO-'::text || (nextval('associationid_id_seq'::regclass))::text)"))
    ContactId = mapped_column(Integer, nullable=False)
    OrganizationName = mapped_column(String(120), nullable=False)
    AssociationType = mapped_column(Enum('Employee', 'Influencer', 'Consultant', 'Contractor', name='associationtype'), nullable=False)
    StartDate = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Designation = mapped_column(String(500))
    EndDate = mapped_column(DateTime)
    Notes = mapped_column(String(500))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='Associations')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Associations')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Associations_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Associations')


class BoardCardTypes(Base):
    __tablename__ = 'BoardCardTypes'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], onupdate='CASCADE', name='BoardCardTypes_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardCardTypes_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardCardTypes_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BoardCardTypes_fk3'),
        PrimaryKeyConstraint('RecId', name='BoardCardTypes_pk'),
        UniqueConstraint('BoardCardId', name='BoardCardTypes_BoardCardId_key')
    )

    BoardCardId = mapped_column(String(90), nullable=False, server_default=text("('BCI-'::text || (nextval('boardcardid_seq'::regclass))::text)"))
    CardName = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    IconURL = mapped_column(LargeBinary)
    BoardId = mapped_column(Integer)
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='BoardCardTypes')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BoardCardTypes')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BoardCardTypes_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BoardCardTypes')


class BoardMembers(Base):
    __tablename__ = 'BoardMembers'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], onupdate='CASCADE', name='BoardMembers_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardMembers_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardMembers_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BoardMembers_fk3'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardMembers_fk4'),
        PrimaryKeyConstraint('RecId', name='BoardMembers_pk'),
        UniqueConstraint('BoardMemberId', name='BoardMembers_BoardMemberId_key')
    )

    BoardMemberId = mapped_column(String(20), nullable=False, server_default=text("('BS-'::text || (nextval('boardmemberid_seq'::regclass))::text)"))
    AccessPermission = mapped_column(Enum('Admin', 'Editor', 'Viewer', 'Commentor', name='accesspermission'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    BoardId = mapped_column(Integer)
    UserId = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='BoardMembers')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BoardMembers')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BoardMembers_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BoardMembers')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='BoardMembers1')


class BoardSettings(Base):
    __tablename__ = 'BoardSettings'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], onupdate='CASCADE', name='BoardSettings_fk4'),
        ForeignKeyConstraint(['BoardOwnerName', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardSettings_fk5'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardSettings_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BoardSettings_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BoardSettings_fk2'),
        PrimaryKeyConstraint('RecId', name='BoardSettings_pk'),
        UniqueConstraint('BoardSettingId', name='BoardSettings_BoardSettingId_key')
    )

    BoardSettingId = mapped_column(String(20), nullable=False, server_default=text("('BSI-'::text || (nextval('boardsettingid_seq'::regclass))::text)"))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    DefaultSortingOrder = mapped_column(Enum('ByAssignee', 'DueDate', 'Priority', 'Tag', name='defaultsortingorder'), nullable=False)
    BoardSettingType = mapped_column(Enum('Public', 'Private', name='boardtype'), nullable=False)
    TimeTrackingEnabled = mapped_column(Boolean, server_default=text('true'))
    BackgroundImageUrl = mapped_column(LargeBinary)
    EnableAuditLogs = mapped_column(Boolean)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    BoardTheme = mapped_column(Enum('Dark', 'Light', 'SystemDefault', name='boardtheme'))
    BoardName = mapped_column(String(120))
    Description = mapped_column(Text)
    BoardOwnerName = mapped_column(String(120))
    BoardId = mapped_column(Integer)

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='BoardSettings')
    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[BoardOwnerName, OrganizationId], back_populates='BoardSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BoardSettings_')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BoardSettings1')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BoardSettings')


class BrandKitFavicons(Base):
    __tablename__ = 'BrandKitFavicons'
    __table_args__ = (
        ForeignKeyConstraint(['BrandKitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='BrandKitFavicons_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKitFavicons_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKitFavicons_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandKitFavicons_fk3'),
        PrimaryKeyConstraint('RecId', name='BrandKitFavicons_pk')
    )

    BrandKitId = mapped_column(Integer, nullable=False)
    FileUrl = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    VariantName = mapped_column(String(120))
    FileName = mapped_column(String(200))
    Filepath = mapped_column(String(200))
    FileSize = mapped_column(Integer)

    BrandKits_: Mapped['BrandKits'] = relationship('BrandKits', back_populates='BrandKitFavicons')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandKitFavicons')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandKitFavicons_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandKitFavicons')


class BrandKitLogos(Base):
    __tablename__ = 'BrandKitLogos'
    __table_args__ = (
        ForeignKeyConstraint(['BrandKitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='BrandKitLogos_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKitLogos_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandKitLogos_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandKitLogos_fk3'),
        PrimaryKeyConstraint('RecId', name='BrandKitLogos_pk')
    )

    BrandKitId = mapped_column(Integer, nullable=False)
    FileUrl = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    VariantName = mapped_column(String(100))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    FileName = mapped_column(String(200))
    Filepath = mapped_column(String(200))
    FileSize = mapped_column(Integer)

    BrandKits_: Mapped['BrandKits'] = relationship('BrandKits', back_populates='BrandKitLogos')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandKitLogos')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandKitLogos_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandKitLogos')


class BrandkitColors(Base):
    __tablename__ = 'BrandkitColors'
    __table_args__ = (
        ForeignKeyConstraint(['BrandKitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='BrandkitColors_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitColors_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitColors_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandkitColors_fk3'),
        PrimaryKeyConstraint('RecId', name='BrandkitColors_pk')
    )

    BrandKitId = mapped_column(Integer, nullable=False)
    ColorName = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Hexcode = mapped_column(String(70))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    BrandKits_: Mapped['BrandKits'] = relationship('BrandKits', back_populates='BrandkitColors')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandkitColors')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandkitColors_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandkitColors')


class BrandkitFonts(Base):
    __tablename__ = 'BrandkitFonts'
    __table_args__ = (
        ForeignKeyConstraint(['BrandKitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='BrandkitFonts_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitFonts_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitFonts_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandkitFonts_fk3'),
        PrimaryKeyConstraint('RecId', name='BrandkitFonts_pk')
    )

    BrandKitId = mapped_column(Integer, nullable=False)
    FontName = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FontStyle = mapped_column(String(250))
    IsPrimary = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    FontSize = mapped_column(Integer)
    IsBold = mapped_column(Boolean, server_default=text('false'))
    IsItalic = mapped_column(Boolean, server_default=text('false'))

    BrandKits_: Mapped['BrandKits'] = relationship('BrandKits', back_populates='BrandkitFonts')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandkitFonts')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandkitFonts_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandkitFonts')


class BrandkitReferences(Base):
    __tablename__ = 'BrandkitReferences'
    __table_args__ = (
        ForeignKeyConstraint(['BrandKitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='BrandkitReferences_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitReferences_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BrandkitReferences_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BrandkitReferences_fk3'),
        PrimaryKeyConstraint('RecId', name='BrandkitReferences_pk')
    )

    BrandKitId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FileUrl = mapped_column(Text)
    Description = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    FileName = mapped_column(String(50))
    FilePath = mapped_column(Text)

    BrandKits_: Mapped['BrandKits'] = relationship('BrandKits', back_populates='BrandkitReferences')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandkitReferences')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandkitReferences_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BrandkitReferences')


class BrandproductServices(Base):
    __tablename__ = 'BrandproductServices'
    __table_args__ = (
        ForeignKeyConstraint(['BrandkitId'], ['BrandKits.RecId'], onupdate='CASCADE', name='Brandproductservices_fk0'),
        ForeignKeyConstraint(['ContactId'], ['OrganizationContacts.RecId'], onupdate='CASCADE', name='Brandproductservices_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Brandproductservices_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Brandproductservices_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Brandproductservices_fk3'),
        PrimaryKeyConstraint('RecId', name='Brandproductservices_pk')
    )

    BusinessType = mapped_column(Enum('Customer', 'Partner', 'Reseller', 'Prospect', name='businesstype'), nullable=False)
    Name = mapped_column(String(255), nullable=False)
    ProductServicesArea = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'), nullable=False)
    ActiveStatus = mapped_column(Enum('Active', 'Inactive', 'Suspended', 'On hold', 'Cancelled', name='status'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    CategoryName = mapped_column(String(250))
    ContactId = mapped_column(Integer)
    StatusDuration = mapped_column(INTERVAL)
    Tags = mapped_column('Tags', Text)
    KeyFeatures = mapped_column(Text)
    ProductUrl = mapped_column(Text)
    BrandkitId = mapped_column(Integer)
    Description = mapped_column(Text)
    ThumbnailUrl = mapped_column(Text)
    ThumbnailName = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    BrandKits_: Mapped[Optional['BrandKits']] = relationship('BrandKits', back_populates='BrandproductServices')
    OrganizationContacts_: Mapped[Optional['OrganizationContacts']] = relationship('OrganizationContacts', back_populates='BrandproductServices')
    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BrandproductServices')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BrandproductServices_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='BrandproductServices')


class Campaigns(Base):
    __tablename__ = 'Campaigns'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignGroup'], ['CampaignGroup.RecId'], onupdate='CASCADE', name='Campaigns_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Campaigns_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Campaigns_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Campaigns_fk4'),
        PrimaryKeyConstraint('RecId', name='Campaigns_pk'),
        UniqueConstraint('CampaignId', name='Campaigns_CampaignId_key')
    )

    CampaignId = mapped_column(String(20), nullable=False, server_default=text("('CMP-'::text || (nextval('campaignid_id_seq'::regclass))::text)"))
    ModeOfCreation = mapped_column(Enum('AI', 'Manual', name='modeofcreation'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Status = mapped_column(Enum('Created', 'Scheduled', 'Draft', 'Pending', 'InProgress', 'Approved', 'Rejected', 'Cancelled', name='campaignstatus'), nullable=False)
    Type = mapped_column(Enum('Regular', 'Date', 'EventDriven', 'Template', 'Variant', name='campaigntype'), nullable=False)
    ApprovalStatus = mapped_column(Enum('Draft', 'Inprogress', 'Approved', 'Rejected', 'Cancelled', name='approvalstatus'), nullable=False)
    Attributes = mapped_column(JSONB, nullable=False)
    ChannelStrategy = mapped_column(Enum('AudiencePrefferance', 'AudienceActiveChannels', 'ManualSelection', name='channelstrategy'), nullable=False)
    VariantDuePer = mapped_column(Enum('Hours', 'Days', name='variantdueper'), nullable=False)
    VariantSelectionCriteria = mapped_column(Enum('Manual', 'ChannelSpecificGoal', 'CommonGoal', name='variantselectioncriteria'), nullable=False)
    CampaignGroup = mapped_column('CampaignGroup', Integer)
    CampaignName = mapped_column(String(250))
    Description = mapped_column(String(300))
    Tags = mapped_column('Tags', String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Currentstep = mapped_column(Integer)
    TemplateId = mapped_column(BigInteger)
    Category = mapped_column(String(220))
    IsTemplate = mapped_column(Boolean)
    StepId = mapped_column(Integer)
    VariantDueQty = mapped_column(Integer)
    VariantDecisionGoal = mapped_column(JSONB)

    CampaignGroup1: Mapped[Optional['CampaignGroup']] = relationship('CampaignGroup', back_populates='Campaigns')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Campaigns')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Campaigns_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Campaigns')
    BroadcastLog: Mapped[List['BroadcastLog']] = relationship('BroadcastLog', uselist=True, back_populates='Campaigns_')
    CampaignAssets: Mapped[List['CampaignAssets']] = relationship('CampaignAssets', uselist=True, back_populates='Campaigns_')
    CampaignAudiences: Mapped[List['CampaignAudiences']] = relationship('CampaignAudiences', uselist=True, back_populates='Campaigns_')
    CampaignChannels: Mapped[List['CampaignChannels']] = relationship('CampaignChannels', uselist=True, back_populates='Campaigns_')
    CampaignEvents: Mapped[List['CampaignEvents']] = relationship('CampaignEvents', uselist=True, back_populates='Campaigns_')
    CampaignGoals: Mapped[List['CampaignGoals']] = relationship('CampaignGoals', uselist=True, back_populates='Campaigns_')
    CampaignKnowledgeBase: Mapped[List['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', uselist=True, back_populates='Campaigns_')
    CampaignSchedules: Mapped[List['CampaignSchedules']] = relationship('CampaignSchedules', uselist=True, back_populates='Campaigns_')
    CampaignVariants: Mapped[List['CampaignVariants']] = relationship('CampaignVariants', uselist=True, back_populates='Campaigns_')
    MessageQueue: Mapped[List['MessageQueue']] = relationship('MessageQueue', uselist=True, back_populates='Campaigns_')
    Suppressions: Mapped[List['Suppressions']] = relationship('Suppressions', uselist=True, back_populates='Campaigns_')
    CampaignChannelMessages: Mapped[List['CampaignChannelMessages']] = relationship('CampaignChannelMessages', uselist=True, back_populates='Campaigns_')
    CampaignTargets: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, back_populates='Campaigns_')


class CompaniesProductServices(Base):
    __tablename__ = 'CompaniesProductServices'
    __table_args__ = (
        ForeignKeyConstraint(['CompanyId'], ['Companies.RecId'], onupdate='CASCADE', name='CompaniesProductServices_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompaniesProductServices_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompaniesProductServices_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CompaniesProductServices_fk4'),
        PrimaryKeyConstraint('RecId', name='CompaniesProductServices_pk')
    )

    CompanyId = mapped_column(Integer, nullable=False)
    Name = mapped_column(String(255), nullable=False)
    Type = mapped_column(Enum('Product', 'Service', 'Solution', 'Platform', 'Other', name='productservicestype'), nullable=False)
    Status = mapped_column(Enum('Active', 'Discontinued', 'Beta', 'Coming Soon', name='companiesproductservicesstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    Category = mapped_column(String(255))
    WebsiteUrl = mapped_column(String(255))
    LogoUrl = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Companies_: Mapped['Companies'] = relationship('Companies', back_populates='CompaniesProductServices')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CompaniesProductServices')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CompaniesProductServices_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CompaniesProductServices')


class CompanyAddress(Base):
    __tablename__ = 'CompanyAddress'
    __table_args__ = (
        ForeignKeyConstraint(['CompanyId'], ['Companies.RecId'], onupdate='CASCADE', name='CompanyAddress_fk5'),
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='CompanyAddress_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanyAddress_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanyAddress_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CompanyAddress_fk4'),
        ForeignKeyConstraint(['State', 'Country'], ['States.StateId', 'States.Country'], onupdate='CASCADE', name='CompanyAddress_fk0'),
        PrimaryKeyConstraint('RecId', name='CompanyAddress_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Type = mapped_column(Text, nullable=False)
    OrganizationId = mapped_column(Integer)
    Name = mapped_column(String(255))
    CompanyId = mapped_column(Integer)
    AddrLine1 = mapped_column(String(255))
    AddrLine2 = mapped_column(String(255))
    City = mapped_column(String(100))
    State = mapped_column(String(90))
    PostalCode = mapped_column(String(20))
    Country = mapped_column(String(30))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    Companies_: Mapped[Optional['Companies']] = relationship('Companies', back_populates='CompanyAddress')
    Countries_: Mapped[Optional['Countries']] = relationship('Countries', back_populates='CompanyAddress')
    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CompanyAddress')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CompanyAddress_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='CompanyAddress')
    States_: Mapped[Optional['States']] = relationship('States', back_populates='CompanyAddress')


class CompanyContacts(Base):
    __tablename__ = 'CompanyContacts'
    __table_args__ = (
        ForeignKeyConstraint(['CompanyId'], ['Companies.RecId'], onupdate='CASCADE', name='CompanyContacts_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanyContacts_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanyContacts_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CompanyContacts_fk2'),
        PrimaryKeyConstraint('RecId', name='CompanyContacts_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Type = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Name = mapped_column(String(255))
    CompanyId = mapped_column(Integer)
    Email = mapped_column(String(255))
    Phone = mapped_column(String(50))
    JobTitle = mapped_column(String(255))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Companies_: Mapped[Optional['Companies']] = relationship('Companies', back_populates='CompanyContacts')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CompanyContacts')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CompanyContacts_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CompanyContacts')


class CompanySociallinks(Base):
    __tablename__ = 'CompanySociallinks'
    __table_args__ = (
        ForeignKeyConstraint(['CompanyId'], ['Companies.RecId'], onupdate='CASCADE', name='CompanySociallinks_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanySociallinks_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CompanySociallinks_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CompanySociallinks_fk4'),
        ForeignKeyConstraint(['SocialPlatformId'], ['SocialMediaPlatforms.RecId'], onupdate='CASCADE', name='CompanySociallinks_fk1'),
        PrimaryKeyConstraint('RecId', name='CompanySociallinks_pk')
    )

    CompanyId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    SocialPlatformId = mapped_column(Integer)
    Url = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Companies_: Mapped['Companies'] = relationship('Companies', back_populates='CompanySociallinks')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CompanySociallinks')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CompanySociallinks_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CompanySociallinks')
    SocialMediaPlatforms_: Mapped[Optional['SocialMediaPlatforms']] = relationship('SocialMediaPlatforms', back_populates='CompanySociallinks')


class ContactAddreses(Base):
    __tablename__ = 'ContactAddreses'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactAddreses_fk0'),
        ForeignKeyConstraint(['Country', 'State'], ['States.Country', 'States.StateId'], onupdate='CASCADE', name='ContactAddreses_fk2'),
        ForeignKeyConstraint(['Country'], ['Countries.CountryCode'], onupdate='CASCADE', name='ContactAddreses_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactAddreses_fk3'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactAddreses_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactAddreses_fk5'),
        PrimaryKeyConstraint('RecId', name='ContactAddreses_pk'),
        UniqueConstraint('AddresseId', name='ContactAddreses_AddresseId_key')
    )

    AddresseId = mapped_column(String(20), nullable=False, server_default=text("('ADD-'::text || (nextval('addresseid_id_seq'::regclass))::text)"))
    ContactId = mapped_column(Integer, nullable=False)
    Region = mapped_column(String(120), nullable=False)
    AddressLine1 = mapped_column(String(500), nullable=False)
    AddressType = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Country = mapped_column(String(30))
    City = mapped_column(String(90))
    State = mapped_column(String(90))
    PostalCode = mapped_column(String(50))
    AddressLine2 = mapped_column(String(500))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactAddreses')
    States_: Mapped[Optional['States']] = relationship('States', back_populates='ContactAddreses')
    Countries_: Mapped[Optional['Countries']] = relationship('Countries', back_populates='ContactAddreses')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactAddreses')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactAddreses_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactAddreses')


class ContactBusinessCard(Base):
    __tablename__ = 'ContactBusinessCard'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactBusinessCard_fk3'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactBusinessCard_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactBusinessCard_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactBusinessCard_fk2'),
        PrimaryKeyConstraint('RecId', name='ContactBusinessCard_pkey')
    )

    RecId = mapped_column(Integer)
    ContactId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    BusinessImage = mapped_column(String(500))
    RefRecId = mapped_column(Integer)
    FileName = mapped_column(String(150))
    FilePath = mapped_column(Text)
    FileSize = mapped_column(String(50))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactBusinessCard')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactBusinessCard')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactBusinessCard_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactBusinessCard')


class ContactChannelMapping(Base):
    __tablename__ = 'ContactChannelMapping'
    __table_args__ = (
        ForeignKeyConstraint(['ChannelId'], ['SocialMediaPlatforms.RecId'], onupdate='CASCADE', name='ContactChannelMapping_fk0'),
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactChannelMapping_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactChannelMapping_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactChannelMapping_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactChannelMapping_fk4'),
        PrimaryKeyConstraint('RecId', name='ContactChannelMapping_pk'),
        Index('ContactChannelMapping_FieldId_index', 'ChannelId', 'ChannelName', 'OrganizationId', unique=True)
    )

    ChannelId = mapped_column(Integer, nullable=False)
    ChannelName = mapped_column(String(50), nullable=False)
    GUID = mapped_column(String(255), nullable=False)
    ConversationId = mapped_column(String(120), nullable=False)
    ContactId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    SocialMediaPlatforms_: Mapped['SocialMediaPlatforms'] = relationship('SocialMediaPlatforms', back_populates='ContactChannelMapping')
    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactChannelMapping')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactChannelMapping')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactChannelMapping_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactChannelMapping')


class ContactNotes(Base):
    __tablename__ = 'ContactNotes'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactNotes_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactNotes_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactNotes_fk3'),
        ForeignKeyConstraint(['NotesBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactNotes_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactNotes_fk4'),
        PrimaryKeyConstraint('RecId', name='ContactNotes_pk'),
        UniqueConstraint('NotesId', name='ContactNotes_NotesId_key')
    )

    NotesId = mapped_column(String(20), nullable=False, server_default=text("('CNOT-'::text || (nextval('notesid_id_seq'::regclass))::text)"))
    ContactId = mapped_column(Integer, nullable=False)
    NotesBy = mapped_column(String, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Note = mapped_column(String(500))
    NotesDateTime = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactNotes')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactNotes')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactNotes_')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[NotesBy, OrganizationId], back_populates='ContactNotes1')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactNotes')


class ContactPreferences(Base):
    __tablename__ = 'ContactPreferences'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactPreferences_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactPreferences_fk3'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='ContactPreferences_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactPreferences_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactPreferences_fk5'),
        ForeignKeyConstraint(['TimeZone'], ['Timezones.TimezoneId'], onupdate='CASCADE', name='ContactPreferences_fk1'),
        PrimaryKeyConstraint('RecId', name='ContactPreferences_pk')
    )

    ContactId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    PromotionalMessages = mapped_column(Boolean, server_default=text('false'))
    TransactionalMessages = mapped_column(Boolean, server_default=text('false'))
    TimeZone = mapped_column(String(90))
    Language = mapped_column(String(90))
    SupportsTemplates = mapped_column(Boolean, server_default=text('false'))
    MaxCharacters = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactPreferences')
    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactPreferences')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='ContactPreferences')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactPreferences_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='ContactPreferences')
    Timezones_: Mapped[Optional['Timezones']] = relationship('Timezones', back_populates='ContactPreferences')


class ContactProfilePicture(Base):
    __tablename__ = 'ContactProfilePicture'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='ContactProfilePicture_fk3'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactProfilePicture_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactProfilePicture_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactProfilePicture_fk2'),
        PrimaryKeyConstraint('RecId', name='ContactProfilePicture_pk')
    )

    ContactId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ContactImage = mapped_column(Text)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    FileName = mapped_column(String(150))
    FilePath = mapped_column(Text)
    FileSize = mapped_column(String(50))

    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='ContactProfilePicture')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactProfilePicture')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactProfilePicture_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactProfilePicture')


class CustomFields(Base):
    __tablename__ = 'CustomFields'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFileds_fk1'),
        ForeignKeyConstraint(['GroupId'], ['CustomeFieldGroup.RecId'], onupdate='CASCADE', name='CustomFields_fk4'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFileds_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CustomFileds_fk3'),
        PrimaryKeyConstraint('RecId', name='CustomFileds_pk'),
        UniqueConstraint('FieldId', name='CustomFields_FieldId_key'),
        Index('CustomFileds1_index', 'FieldId', 'OrganizationId', unique=True)
    )

    FieldId = mapped_column(String(20), nullable=False, server_default=text("('FI-'::text || (nextval('fieldid_id_seq'::regclass))::text)"))
    FieldType = mapped_column(Enum('Email', 'Date', 'Amount', 'Integer', 'Decimal', 'List', 'Url', 'Text', 'Date&Time', 'Percent', 'Checkbox', 'LongInteger', name='fieldtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FieldName = mapped_column(String(50))
    FieldLabel = mapped_column(String(30))
    AllowDuplicates = mapped_column(Boolean, server_default=text('true'))
    ShowTooltip = mapped_column(Boolean, server_default=text('true'))
    IsMandatory = mapped_column(Boolean, server_default=text('true'))
    Tooltip = mapped_column(String(500))
    DefaultValue = mapped_column(String(60))
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    GroupId = mapped_column(Integer)
    Area = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'))
    ObjectName = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CustomFields')
    CustomeFieldGroup_: Mapped[Optional['CustomeFieldGroup']] = relationship('CustomeFieldGroup', back_populates='CustomFields')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CustomFields_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CustomFields')
    CustomFieldListValues: Mapped[List['CustomFieldListValues']] = relationship('CustomFieldListValues', uselist=True, back_populates='CustomFields_')
    CustomFieldTranslations: Mapped[List['CustomFieldTranslations']] = relationship('CustomFieldTranslations', uselist=True, back_populates='CustomFields_')
    CustomFieldValues: Mapped[List['CustomFieldValues']] = relationship('CustomFieldValues', uselist=True, back_populates='CustomFields_')


class DataImportErrorLogs(Base):
    __tablename__ = 'DataImportErrorLogs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DataImportErrorLog_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DataImportErrorLog_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='DataImportErrorLog_fk3'),
        ForeignKeyConstraint(['TaskId'], ['DataImportTaskLogs.TaskId'], onupdate='CASCADE', name='DataImportErrorLog_fk0'),
        PrimaryKeyConstraint('RecId', name='DataImportErrorLog_pk')
    )

    TaskId = mapped_column(String(20), nullable=False)
    CustomFieldentity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    RowNumber = mapped_column(Integer)
    FailureReason = mapped_column(Text)
    ErrorDescription = mapped_column(String(220))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    SheetName = mapped_column(String(40))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DataImportErrorLogs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DataImportErrorLogs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='DataImportErrorLogs')
    DataImportTaskLogs_: Mapped['DataImportTaskLogs'] = relationship('DataImportTaskLogs', back_populates='DataImportErrorLogs')


class Demographic(Base):
    __tablename__ = 'Demographic'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Demographic_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Demographic_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Demographic_fk3'),
        ForeignKeyConstraint(['RefRecId'], ['Contacts.RecId'], onupdate='CASCADE', name='Demographic_fk4'),
        PrimaryKeyConstraint('RecId', name='Demographic_pk'),
        UniqueConstraint('FieldId', name='Demographic_FieldId_key')
    )

    FieldId = mapped_column(String(20), nullable=False, server_default=text("('DFI-'::text || (nextval('demographic_seq'::regclass))::text)"))
    FieldType = mapped_column(Enum('Email', 'Date', 'Amount', 'Integer', 'Decimal', 'List', 'Url', 'Text', 'Date&Time', 'Percent', 'Checkbox', 'LongInteger', name='fieldtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FieldName = mapped_column(String(50))
    FieldLabel = mapped_column(String(30))
    AllowDuplicates = mapped_column(Boolean, server_default=text('true'))
    ShowTooltip = mapped_column(Boolean, server_default=text('true'))
    IsMandatory = mapped_column(Boolean, server_default=text('true'))
    Tooltip = mapped_column(String(500))
    DefaultValue = mapped_column(String(60))
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Demographic')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Demographic_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Demographic')
    Contacts_: Mapped[Optional['Contacts']] = relationship('Contacts', back_populates='Demographic')
    DemographicFieldListValues: Mapped[List['DemographicFieldListValues']] = relationship('DemographicFieldListValues', uselist=True, back_populates='Demographic_')
    DemographicFieldTranslations: Mapped[List['DemographicFieldTranslations']] = relationship('DemographicFieldTranslations', uselist=True, back_populates='Demographic_')
    DemographicFieldValues: Mapped[List['DemographicFieldValues']] = relationship('DemographicFieldValues', uselist=True, back_populates='Demographic_')


class FieldConfigurations(Base):
    __tablename__ = 'FieldConfigurations'
    __table_args__ = (
        ForeignKeyConstraint(['GroupId'], ['FieldGroup.RecId'], onupdate='CASCADE', name='FieldConfigurations_fk0'),
        PrimaryKeyConstraint('RecId', name='FieldConfigurations_pk'),
        UniqueConstraint('FieldId', name='FieldConfigurations_FieldId_key')
    )

    FieldId = mapped_column(String(20), nullable=False)
    Customfieldentity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    FieldName = mapped_column(String(150), nullable=False)
    RecId = mapped_column(Integer)
    Area = mapped_column(Enum('Contacts', 'Campaigns', 'Automations', 'Template', 'Board', name='area'), nullable=False)
    FieldDataType = mapped_column(String(30))
    Sequences = mapped_column(Integer)
    GroupId = mapped_column(Integer)

    FieldGroup_: Mapped[Optional['FieldGroup']] = relationship('FieldGroup', back_populates='FieldConfigurations')
    AssociationsFieldConfigurations: Mapped[List['AssociationsFieldConfigurations']] = relationship('AssociationsFieldConfigurations', uselist=True, back_populates='FieldConfigurations_')
    ContactFieldConfigurations: Mapped[List['ContactFieldConfigurations']] = relationship('ContactFieldConfigurations', uselist=True, back_populates='FieldConfigurations_')


class OrgChannelProviderLogs(Base):
    __tablename__ = 'OrgChannelProviderLogs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgChannelProviderLogs_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgChannelProviderLogs_fk2'),
        ForeignKeyConstraint(['OrganizationChannelSettingId'], ['OrganizationChannelProviderConfig.RecId'], onupdate='CASCADE', name='OrgChannelProviderLogs_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgChannelProviderLogs_fk3'),
        PrimaryKeyConstraint('RecId', name='OrgChannelProviderLogs_pk')
    )

    Status = mapped_column(Enum('success', 'fail', name='apistatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    OrganizationChannelSettingId = mapped_column(Integer)
    TIMESTAMP = mapped_column(DateTime)
    ErrorMessage = mapped_column(Text)
    ResponseCode = mapped_column(String(50))
    LatencyMs = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgChannelProviderLogs')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgChannelProviderLogs_')
    OrganizationChannelProviderConfig_: Mapped[Optional['OrganizationChannelProviderConfig']] = relationship('OrganizationChannelProviderConfig', back_populates='OrgChannelProviderLogs')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='OrgChannelProviderLogs')


class OrgKnowledgeBaseEntries(Base):
    __tablename__ = 'OrgKnowledgeBaseEntries'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgKnowledgeBaseEntries_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgKnowledgeBaseEntries_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgKnowledgeBaseEntries_fk3'),
        ForeignKeyConstraint(['ProviderId', 'OrganizationId'], ['StorageProviders.ProviderId', 'StorageProviders.OrganizationId'], onupdate='CASCADE', name='OrgKnowledgeBaseEntries_fk4'),
        ForeignKeyConstraint(['UploadedByUser', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgKnowledgeBaseEntries_fk0'),
        PrimaryKeyConstraint('RecId', name='OrgKnowledgeBaseEntries_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Title = mapped_column(String(255), nullable=False)
    SourceType = mapped_column(Enum('ProductService', 'Companyinfo', 'Support', 'Faq', 'Training', name='sourcetype'), nullable=False)
    ContentType = mapped_column(Enum('Document', 'Url', 'TEXT', name='contenttype'), nullable=False)
    Visibility = mapped_column(Enum('Internal', 'Public', 'Salesagentonly', name='visibility'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    ContentUrl = mapped_column(Text)
    ContentText = mapped_column(Text)
    Tags = mapped_column('Tags', Text)
    LanguageCode = mapped_column(String(10))
    UploadedByUser = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ProviderId = mapped_column(String(20))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgKnowledgeBaseEntries')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgKnowledgeBaseEntries_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgKnowledgeBaseEntries')
    StorageProviders_: Mapped[Optional['StorageProviders']] = relationship('StorageProviders', back_populates='OrgKnowledgeBaseEntries')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UploadedByUser, OrganizationId], back_populates='OrgKnowledgeBaseEntries1')


class OrgNotificationPreferences(Base):
    __tablename__ = 'OrgNotificationPreferences'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgNotificationPreferences_fk2'),
        ForeignKeyConstraint(['EmailTemplate', 'OrganizationId'], ['EmailTemplate.TemplateId', 'EmailTemplate.OrganizationId'], onupdate='CASCADE', name='OrgNotificationPreferences_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='OrgNotificationPreferences_fk3'),
        ForeignKeyConstraint(['NotificationTypeId'], ['NotificationTypes.RecId'], onupdate='CASCADE', name='OrgNotificationPreferences_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='OrgNotificationPreferences_fk4'),
        PrimaryKeyConstraint('RecId', name='OrgNotificationPreferences_pk'),
        Index('Prefferances_NotificationTypeId_index', 'NotificationTypeId', 'OrganizationId', unique=True)
    )

    NotificationTypeId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    EmailTemplate = mapped_column('EmailTemplate', String(30))
    NotificationMessage = mapped_column(Text)
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='OrgNotificationPreferences')
    EmailTemplate1: Mapped[Optional['EmailTemplate']] = relationship('EmailTemplate', back_populates='OrgNotificationPreferences')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='OrgNotificationPreferences_')
    NotificationTypes_: Mapped['NotificationTypes'] = relationship('NotificationTypes', back_populates='OrgNotificationPreferences')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='OrgNotificationPreferences')


class PeopleListValue(Base):
    __tablename__ = 'PeopleListValue'
    __table_args__ = (
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], onupdate='CASCADE', name='PeopleListValue_fk1'),
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], onupdate='CASCADE', name='PeopleListValue_fk6'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='PeopleListValue_fk3'),
        ForeignKeyConstraint(['Email'], ['Contacts.Email'], onupdate='CASCADE', name='PeopleListValue_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='PeopleListValue_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='PeopleListValue_fk5'),
        ForeignKeyConstraint(['PeoplelistId'], ['PeopleList.RecId'], onupdate='CASCADE', name='PeopleListValue_fk0'),
        PrimaryKeyConstraint('RecId', name='PeopleListValue_pk'),
        UniqueConstraint('PeoplelistValueId', name='PeopleListValue_PeoplelistValueId_key')
    )

    PeoplelistValueId = mapped_column(String(20), nullable=False, server_default=text("('PVI-'::text || (nextval('peoplelistvalueid_id_seq'::regclass))::text)"))
    PeoplelistId = mapped_column(Integer, nullable=False)
    Email = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ContactId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Name = mapped_column(String(250))

    Contacts_: Mapped[Optional['Contacts']] = relationship('Contacts', foreign_keys=[ContactId], back_populates='PeopleListValue')
    Contacts1: Mapped[Optional['Contacts']] = relationship('Contacts', foreign_keys=[ContactId], back_populates='PeopleListValue_')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='PeopleListValue')
    Contacts2: Mapped['Contacts'] = relationship('Contacts', foreign_keys=[Email], back_populates='PeopleListValue1')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='PeopleListValue_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='PeopleListValue')
    PeopleList_: Mapped['PeopleList'] = relationship('PeopleList', back_populates='PeopleListValue')


class RolePrivileges(Base):
    __tablename__ = 'RolePrivileges'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='RolePrivileges_fk3'),
        ForeignKeyConstraint(['FunctionalEntityId'], ['FunctionalEntities.FunctionalEntityId'], onupdate='CASCADE', name='RolePrivileges_fk1'),
        ForeignKeyConstraint(['FunctionalEntityName'], ['FunctionalEntities.FunctionalEntityName'], onupdate='CASCADE', name='RolePrivileges_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='RolePrivileges_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='RolePrivileges_fk5'),
        ForeignKeyConstraint(['RoleId'], ['Roles.RoleId'], onupdate='CASCADE', name='RolePrivileges_fk0'),
        PrimaryKeyConstraint('RecId', name='RolePrivileges_pk'),
        UniqueConstraint('PrivilegeId', name='RolePrivileges_PrivilegeId_key'),
        Index('RolePrivileges_RoleId_index', 'RoleId', 'FunctionalEntityId', 'OrganizationId')
    )

    PrivilegeId = mapped_column(String(20), nullable=False, server_default=text("('PRIV-'::text || (nextval('privilegeid_id_seq'::regclass))::text)"))
    RoleId = mapped_column(String(20), nullable=False)
    FunctionalEntityId = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FunctionalEntityName = mapped_column(String(30))
    Read = mapped_column(Boolean, server_default=text('true'))
    Write = mapped_column(Boolean, server_default=text('true'))
    Update = mapped_column(Boolean, server_default=text('true'))
    Delete = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='RolePrivileges')
    FunctionalEntities_: Mapped['FunctionalEntities'] = relationship('FunctionalEntities', foreign_keys=[FunctionalEntityId], back_populates='RolePrivileges')
    FunctionalEntities1: Mapped[Optional['FunctionalEntities']] = relationship('FunctionalEntities', foreign_keys=[FunctionalEntityName], back_populates='RolePrivileges_')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='RolePrivileges_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='RolePrivileges')
    Roles_: Mapped['Roles'] = relationship('Roles', back_populates='RolePrivileges')


class Shelfs(Base):
    __tablename__ = 'Shelfs'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], onupdate='CASCADE', name='Shelfs_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Shelfs_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Shelfs_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Shelfs_fk4'),
        PrimaryKeyConstraint('RecId', name='Shelfs_pk'),
        UniqueConstraint('ShelfId', name='Shelfs_ShelfId_key')
    )

    ShelfId = mapped_column(String(20), nullable=False, server_default=text("('SH-'::text || (nextval('shelfid_id_seq'::regclass))::text)"))
    ShelfName = mapped_column(String(150), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ColorPallete = mapped_column(String(50))
    SortOrder = mapped_column(Integer)
    Image = mapped_column(LargeBinary)
    Description = mapped_column(Text)
    BoardId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    WIPLimit = mapped_column(Integer, server_default=text('0'))

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='Shelfs')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Shelfs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Shelfs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Shelfs')
    StatusSettings: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, back_populates='Shelfs_')
    Tasks: Mapped[List['Tasks']] = relationship('Tasks', uselist=True, back_populates='Shelfs_')
    TaskLogs: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, back_populates='Shelfs_')


class Status(Base):
    __tablename__ = 'Status'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], onupdate='CASCADE', name='Status_fk5'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Status_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Status_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Status_fk3'),
        PrimaryKeyConstraint('RecId', name='Status_pk'),
        UniqueConstraint('StatusId', name='Status_StatusId_key')
    )

    StatusId = mapped_column(String(20), nullable=False, server_default=text("('SI-'::text || (nextval('statusid_id_seq'::regclass))::text)"))
    StatusName = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    StatusDescription = mapped_column(String(300))
    PreviousSteps = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    SubOrganizationId = mapped_column(Integer)
    BoardId = mapped_column(Integer)
    IsDeletable = mapped_column(Boolean, server_default=text('false'))

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='Status')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Status')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Status_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Status_')
    StatusSettings: Mapped[List['StatusSettings']] = relationship('StatusSettings', uselist=True, back_populates='Status_')


class Surveys(Base):
    __tablename__ = 'Surveys'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Surveys_fk2'),
        ForeignKeyConstraint(['Language'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='Surveys_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Surveys_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Surveys_fk4'),
        ForeignKeyConstraint(['SurveyCategory'], ['SurveyCategories.RecId'], onupdate='CASCADE', name='Surveys_fk0'),
        PrimaryKeyConstraint('RecId', name='Surveys_pk'),
        UniqueConstraint('SurveyId', name='Surveys_SurveyId_key')
    )

    SurveyId = mapped_column(String(50), nullable=False, server_default=text("('Survey-'::text || (nextval('surveyid_id_seq'::regclass))::text)"))
    Title = mapped_column(String(250), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    SurveyCategory = mapped_column(Integer)
    Description = mapped_column(String(300))
    Language = mapped_column(String(20))
    IsTemplate = mapped_column(Boolean, server_default=text('false'))
    IsPublished = mapped_column(Boolean, server_default=text('false'))
    Tags = mapped_column('Tags', Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Surveys')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='Surveys')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Surveys_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='Surveys')
    SurveyCategories_: Mapped[Optional['SurveyCategories']] = relationship('SurveyCategories', back_populates='Surveys')
    SurveyDesignVersions: Mapped[List['SurveyDesignVersions']] = relationship('SurveyDesignVersions', uselist=True, back_populates='Surveys_')
    SurveyResponses: Mapped[List['SurveyResponses']] = relationship('SurveyResponses', uselist=True, back_populates='Surveys_')
    SurveyStats: Mapped[List['SurveyStats']] = relationship('SurveyStats', uselist=True, back_populates='Surveys_')


class UserGroupMappings(Base):
    __tablename__ = 'UserGroupMappings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserGroupMappings_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserGroupMappings_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserGroupMappings_fk4'),
        ForeignKeyConstraint(['UserGroupId'], ['UserGroups.RecId'], onupdate='CASCADE', name='UserGroupMappings_fk0'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserGroupMappings_fk1'),
        PrimaryKeyConstraint('RecId', name='UserGroupMappings_pk')
    )

    UserGroupId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    UserId = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserGroupMappings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserGroupMappings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserGroupMappings')
    UserGroups_: Mapped['UserGroups'] = relationship('UserGroups', back_populates='UserGroupMappings')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='UserGroupMappings1')


class UserRemainders(Base):
    __tablename__ = 'UserRemainders'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRemainders_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRemainders_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserRemainders_fk4'),
        ForeignKeyConstraint(['TemplateId', 'OrganizationId'], ['EmailTemplate.TemplateId', 'EmailTemplate.OrganizationId'], onupdate='CASCADE', name='UserRemainders_fk1'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRemainders_fk0'),
        PrimaryKeyConstraint('RecId', name='UserRemainders_pk')
    )

    UserId = mapped_column(String(120), nullable=False)
    WeekDay = mapped_column(Enum('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'None', name='weekday'), nullable=False)
    DayInMonth = mapped_column(Enum('FirstDay', 'LastDay', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th', '11th', '12th', '13th', '14th', '15th', '16th', '17th', '18th', '19th', '20th', '21st', '22nd', '23rd', '24th', '25th', '26th', '27th', '28th', '29th', '30th', 'None', name='dayinmonth'), nullable=False)
    Time = mapped_column('Time', Time, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Reminder = mapped_column(Enum('TaskDuedate', 'TaskOverdue', 'ChecklistItemsPending', 'NoActivityOnTasks', 'TooManyOverdues', name='reminder'), nullable=False)
    ReminderType = mapped_column(Enum('DoesNotRepeat', 'Daily', 'Weekdays', 'Weekly', 'Monthly', 'Yearly', 'Custom', name='remindertype'), nullable=False)
    RemainderId = mapped_column(String(20), server_default=text("('REM-'::text || (nextval('userremainders_id_seq'::regclass))::text)"))
    RemainderMessage = mapped_column(Text)
    TemplateId = mapped_column(String(30))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserRemainders')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserRemainders_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserRemainders')
    EmailTemplate_: Mapped[Optional['EmailTemplate']] = relationship('EmailTemplate', back_populates='UserRemainders')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='UserRemainders1')


class UserRoleMappings(Base):
    __tablename__ = 'UserRoleMappings'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRoleMappings_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRoleMappings_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='UserRoleMappings_fk4'),
        ForeignKeyConstraint(['RoleId'], ['Roles.RoleId'], onupdate='CASCADE', name='UserRoleMappings_fk0'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='UserRoleMappings_fk1'),
        PrimaryKeyConstraint('RecId', name='UserRoleMappings_pk'),
        UniqueConstraint('RoleMappingId', name='UserRoleMappings_RoleMappingId_key'),
        Index('RoleMappings_RoleId_index', 'RoleId', 'UserId', 'OrganizationId')
    )

    RoleMappingId = mapped_column(String(30), nullable=False, server_default=text("('ROLEMAP-'::text || (nextval('rolemappingid_id_seq'::regclass))::text)"))
    RoleId = mapped_column(String(20), nullable=False)
    UserId = mapped_column(String(120), nullable=False)
    EffectiveFrom = mapped_column(DateTime, nullable=False)
    EffectiveTo = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='UserRoleMappings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='UserRoleMappings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='UserRoleMappings')
    Roles_: Mapped['Roles'] = relationship('Roles', back_populates='UserRoleMappings')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='UserRoleMappings1')


class WorkFlowTrackingTable(Base):
    __tablename__ = 'WorkFlowTrackingTable'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingTable_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingTable_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingTable_fk4'),
        ForeignKeyConstraint(['WorkFlowTemplateId', 'OrganizationId'], ['WorkflowTemplateTable.WorkflowId', 'WorkflowTemplateTable.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingTable_fk0'),
        PrimaryKeyConstraint('RecId', name='workFlowTrackingTable_pk'),
        Index('TrackingId_index', 'TrackingId', 'OrganizationId', unique=True)
    )

    TrackingId = mapped_column(String(20), nullable=False, server_default=text("('T'::text || nextval('workflowtrackingtable_id_seq'::regclass))"))
    TrackingContext = mapped_column(Enum('ToDoMGNT', 'Campaign', name='trackingcontext'), nullable=False)
    WorkFlowTemplateId = mapped_column(String(120), nullable=False)
    WorkFlowTrackingStatus = mapped_column(Enum('Created', 'InReview', 'Approved', 'Rejected', 'Completed', name='workflowtrackingstatus'), nullable=False)
    StartDateTime = mapped_column(DateTime, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ContextRecid = mapped_column(Integer)
    CompletedDateTime = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ContextTransRecId = mapped_column(Integer)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkFlowTrackingTable')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkFlowTrackingTable_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkFlowTrackingTable')
    WorkflowTemplateTable_: Mapped['WorkflowTemplateTable'] = relationship('WorkflowTemplateTable', back_populates='WorkFlowTrackingTable')
    WorkFlowTrackingWorkItems: Mapped[List['WorkFlowTrackingWorkItems']] = relationship('WorkFlowTrackingWorkItems', uselist=True, back_populates='WorkFlowTrackingTable_')


class WorkflowTemplateLines(Base):
    __tablename__ = 'WorkflowTemplateLines'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTempLines_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTempLines_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='WorkflowTempLines_fk3'),
        ForeignKeyConstraint(['WorkflowTemplateRecId'], ['WorkflowTemplateTable.RecId'], onupdate='CASCADE', name='WorkflowTempLines_fk0'),
        PrimaryKeyConstraint('RecId', name='WorkflowTempLines_pk')
    )

    ConditionType = mapped_column(Enum('AlwaysExecute', 'ConditionalBased', name='conditiontype'), nullable=False)
    CompletionPolicy = mapped_column(Enum('SingleApprover', 'AllApprovers', 'MajorityOfApprovers', name='completionpolicy'), nullable=False)
    SlaDurationUnit = mapped_column(Enum('Days', 'Weeks', 'Months', name='sladurationunit'), nullable=False)
    StepNumber = mapped_column(Integer, nullable=False)
    LineNumber = mapped_column(Integer, nullable=False)
    ParticipantType = mapped_column(Enum('RoleBased', 'UserBased', 'UserGroupBased', name='participanttype'), nullable=False)
    StepType = mapped_column(Enum('Review', 'Approval', name='steptype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Condition = mapped_column(Text)
    SlaDuration = mapped_column(Integer)
    SlaRemainderBefore = mapped_column(Integer)
    ParticipantRole = mapped_column(String(500))
    ParticipantUser = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    WorkflowTemplateRecId = mapped_column(Integer)
    ParticipantUserGroups = mapped_column(Text)
    FalseNextStep = mapped_column(Integer)
    TrueNextStep = mapped_column(Integer)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkflowTemplateLines')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkflowTemplateLines_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkflowTemplateLines')
    WorkflowTemplateTable_: Mapped[Optional['WorkflowTemplateTable']] = relationship('WorkflowTemplateTable', back_populates='WorkflowTemplateLines')


class WorkingTimeTemplateLines(Base):
    __tablename__ = 'WorkingTimeTemplateLines'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateLines_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateLines_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='WorkingTimeTemplateLines_fk3'),
        ForeignKeyConstraint(['WorkflowTemplateRecId'], ['WorkingTimeTemplateTable.RecId'], onupdate='CASCADE', name='WorkingTimeTemplateLines_fk0'),
        PrimaryKeyConstraint('RecId', name='WorkingTimeTemplateLines_pk')
    )

    WorkflowTemplateRecId = mapped_column(Integer, nullable=False)
    WeekDay = mapped_column(Enum('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'None', name='weekday'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    IsOpen = mapped_column(Boolean, server_default=text('false'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    StartTime = mapped_column(String(50))
    EndTime = mapped_column(String(50))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkingTimeTemplateLines')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkingTimeTemplateLines_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkingTimeTemplateLines')
    WorkingTimeTemplateTable_: Mapped['WorkingTimeTemplateTable'] = relationship('WorkingTimeTemplateTable', back_populates='WorkingTimeTemplateLines')


class AssociationsFieldConfigurations(Base):
    __tablename__ = 'AssociationsFieldConfigurations'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AssociationsFieldConfigurations_fk1'),
        ForeignKeyConstraint(['FieldId'], ['FieldConfigurations.FieldId'], onupdate='CASCADE', name='AssociationsFieldConfigurations_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='AssociationsFieldConfigurations_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='AssociationsFieldConfigurations_fk3'),
        PrimaryKeyConstraint('RecId', name='AssociationsFieldConfigurations_pk')
    )

    FieldId = mapped_column(String(20), nullable=False)
    Customfieldentity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    FieldName = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    PlaceHolder = mapped_column(String(50))
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    IsMandatory = mapped_column(Boolean)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='AssociationsFieldConfigurations')
    FieldConfigurations_: Mapped['FieldConfigurations'] = relationship('FieldConfigurations', back_populates='AssociationsFieldConfigurations')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='AssociationsFieldConfigurations_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='AssociationsFieldConfigurations')


class BroadcastLog(Base):
    __tablename__ = 'BroadcastLog'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='BroadcastLog_fk1'),
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], onupdate='CASCADE', name='BroadcastLog_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BroadcastLog_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='BroadcastLog_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='BroadcastLog_fk4'),
        PrimaryKeyConstraint('RecId', name='BroadcastLog_pk')
    )

    Name = mapped_column(String(250), nullable=False)
    Status = mapped_column('Status', Enum('Created', 'Pending Approval', 'Scheduled', 'Disseminated', 'In-Progress', 'Delivered', 'Opened', 'Engaged', 'Bounced', 'Completed', 'Archived', name='logstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ContactId = mapped_column(Integer)
    CampaignId = mapped_column(Integer)
    Channel = mapped_column(String(20))
    Message = mapped_column(Text)
    Source = mapped_column(String(45))
    SendTime = mapped_column(DateTime)
    Sid = mapped_column(String(250))
    ToMsisdn = mapped_column(String(250))
    FromMsisdn = mapped_column(String(250))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped[Optional['Campaigns']] = relationship('Campaigns', back_populates='BroadcastLog')
    Contacts_: Mapped[Optional['Contacts']] = relationship('Contacts', back_populates='BroadcastLog')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='BroadcastLog')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='BroadcastLog_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='BroadcastLog')


class CampaignAssets(Base):
    __tablename__ = 'CampaignAssets'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignAssets_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAssets_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAssets_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignAssets_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignAssets_pk'),
        UniqueConstraint('AssetsId', name='CampaignAssets_AssetsId_key')
    )

    AssetsId = mapped_column(String(20), nullable=False, server_default=text("('ASSID-'::text || nextval('assetsid_id_seq'::regclass))"))
    AssetType = mapped_column(Enum('Document', 'Survey', 'URL', 'Calendar', name='assettype'), nullable=False)
    Name = mapped_column(String(250), nullable=False)
    StorageUrl = mapped_column(Text, nullable=False)
    Metadata = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CampaignId = mapped_column(Integer)
    AssetrefRecId = mapped_column(BigInteger)
    Description = mapped_column(Text)
    MimeType = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped[Optional['Campaigns']] = relationship('Campaigns', back_populates='CampaignAssets')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignAssets')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignAssets_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignAssets')


class CampaignAudiences(Base):
    __tablename__ = 'CampaignAudiences'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignAudiences_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAudiences_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAudiences_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignAudiences_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignAudiences_pk'),
        UniqueConstraint('AudiencesId', name='CampaignAudiences_AudiencesId_key')
    )

    AudiencesId = mapped_column(String(20), nullable=False, server_default=text("('CA-'::text || nextval('audiencesid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    SourceRefId = mapped_column(JSONB)
    QueryJson = mapped_column(JSONB)
    DedupeKey = mapped_column(Text)
    IncludeRules = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    SourceType = mapped_column(Enum('PeopleList', 'Tags', 'CampaignGroup', 'Demographic', 'QueryBuilder', 'Manual', name='campaignaudiencessourcetype'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignAudiences')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignAudiences')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignAudiences_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignAudiences')


class CampaignChannels(Base):
    __tablename__ = 'CampaignChannels'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignChannels_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignChannels_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignChannels_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignChannels_fk4'),
        PrimaryKeyConstraint('RecId', name='CampaignChannels_pk'),
        UniqueConstraint('Id', name='CampaignChannels_Id_key')
    )

    Id = mapped_column(String(20), nullable=False, server_default=text("('CCID-'::text || nextval('campaignchannels_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Voice', 'Inapp', 'Webhook', name='channeltype'), nullable=False)
    Enabled = mapped_column(Boolean, nullable=False, server_default=text('true'))
    QuietHours = mapped_column(JSONB, nullable=False)
    FromBrand = mapped_column(JSONB, nullable=False)
    FrequencyCap = mapped_column(JSONB, nullable=False)
    Content = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Priority = mapped_column(Enum('Low', 'Medium', 'High', 'Urgent', name='priority'), nullable=False)
    FallbackOrder = mapped_column(Integer)
    ProviderAccountId = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Type = mapped_column(Enum('AudiencePreferred', 'AllActive', 'ManualSelect', name='campaignchannelstype'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignChannels')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignChannels')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignChannels_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignChannels')


class CampaignEvents(Base):
    __tablename__ = 'CampaignEvents'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignEvents_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignEvents_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignEvents_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignEvents_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignEvents_pk'),
        UniqueConstraint('EventId', name='CampaignEvents_EventId_key')
    )

    EventId = mapped_column(String(20), nullable=False, server_default=text("('CCID-'::text || nextval('eventid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    EventType = mapped_column(Enum('DateDriven', 'EventTriggered', name='eventtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Priority = mapped_column(Enum('Low', 'Medium', 'High', 'Urgent', name='priority'), nullable=False)
    EventKey = mapped_column(Text)
    SourceSystem = mapped_column(Text)
    Description = mapped_column(Text)
    Enabled = mapped_column(Boolean)
    DelaysSecond = mapped_column(Integer)
    ConditionsJson = mapped_column(JSONB)
    CooldownJson = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignEvents')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignEvents')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignEvents_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignEvents')


class CampaignGoals(Base):
    __tablename__ = 'CampaignGoals'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignGoals_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignGoals_fk1'),
        ForeignKeyConstraint(['MetricCatalogId'], ['MetricCatalog.RecId'], name='campaigngoals_fk04'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignGoals_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignGoals_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignGoals_pk'),
        UniqueConstraint('GoleId', name='CampaignGoals_GoleId_key')
    )

    GoleId = mapped_column(String(20), nullable=False, server_default=text("('CG-'::text || nextval('goleid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    GoalType = mapped_column(Enum('Open', 'Click', 'Reply', 'Conversion', 'PageView', 'CustomEvent', 'Revenue', name='goaltype'), nullable=False)
    Metadata = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    TargetValue = mapped_column(Numeric(18, 4))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    MetricCatalogId = mapped_column(Integer)

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignGoals')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignGoals')
    MetricCatalog_: Mapped[Optional['MetricCatalog']] = relationship('MetricCatalog', back_populates='CampaignGoals')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignGoals_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignGoals')


class CampaignKnowledgeBase(Base):
    __tablename__ = 'CampaignKnowledgeBase'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignKnowledgeBase_fk4'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignKnowledge_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignKnowledge_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignKnowledge_fk3'),
        ForeignKeyConstraint(['ProviderId', 'OrganizationId'], ['StorageProviders.ProviderId', 'StorageProviders.OrganizationId'], onupdate='CASCADE', name='CampaignKnowledge_fk4'),
        ForeignKeyConstraint(['UploadedByUser', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignKnowledge_fk0'),
        PrimaryKeyConstraint('RecId', name='CampaignKnowledge_pk')
    )

    OrganizationId = mapped_column(Integer, nullable=False)
    Title = mapped_column(String(255), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(Text)
    SourceType = mapped_column(Enum('ProductService', 'Companyinfo', 'Support', 'Faq', 'Training', name='sourcetype'))
    ContentType = mapped_column(Enum('Document', 'Url', 'TEXT', name='contenttype'))
    ContentUrl = mapped_column(Text)
    ContentTEXT = mapped_column(Text)
    Tags = mapped_column('Tags', Text)
    Visibility = mapped_column(Enum('Internal', 'Public', 'Salesagentonly', name='visibility'))
    LanguageCode = mapped_column(String(10))
    UploadedByUser = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    CampaignId = mapped_column(Integer)
    ProviderId = mapped_column(String(20))

    Campaigns_: Mapped[Optional['Campaigns']] = relationship('Campaigns', back_populates='CampaignKnowledgeBase')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignKnowledgeBase')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignKnowledgeBase_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignKnowledgeBase')
    StorageProviders_: Mapped[Optional['StorageProviders']] = relationship('StorageProviders', back_populates='CampaignKnowledgeBase')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UploadedByUser, OrganizationId], back_populates='CampaignKnowledgeBase1')
    CampaignAKnowledgeBaseDocs: Mapped[List['CampaignAKnowledgeBaseDocs']] = relationship('CampaignAKnowledgeBaseDocs', uselist=True, back_populates='CampaignKnowledgeBase_')


class CampaignSchedules(Base):
    __tablename__ = 'CampaignSchedules'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignSchedules_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignSchedules_fk3'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignSchedules_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignSchedules_fk5'),
        PrimaryKeyConstraint('RecId', name='CampaignSchedules_pk'),
        UniqueConstraint('ScheduleId', name='CampaignSchedules_ScheduleId_key')
    )

    ScheduleId = mapped_column(String(20), nullable=False, server_default=text("('SCH-'::text || nextval('scheduleid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    ScheduleType = mapped_column(Enum('OneTime', 'Recurring', 'EventTriggered', 'RelativeDate', name='scheduletype'), nullable=False)
    Timezone = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    StartsAt = mapped_column(DateTime)
    EndsAt = mapped_column(DateTime)
    Cron = mapped_column(JSONB)
    RelativeRule = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignSchedules')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignSchedules')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignSchedules_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignSchedules')


class CampaignVariants(Base):
    __tablename__ = 'CampaignVariants'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignVariants_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignVariants_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignVariants_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignVariants_fk3'),
        PrimaryKeyConstraint('RecId', name='CampaignVariants_pk'),
        UniqueConstraint('VariantsId', name='CampaignVariants_VariantsId_key')
    )

    VariantsId = mapped_column(String(20), nullable=False, server_default=text("('CV-'::text || nextval('variantsid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    Name = mapped_column(Text, nullable=False)
    Strategy = mapped_column(String(120), nullable=False, server_default=text("'ab'::character varying"))
    AllocationType = mapped_column(Enum('Percentage', 'Quantity', name='allocationtype'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    AllocationPct = mapped_column(Numeric(5, 2))
    AllocationQty = mapped_column(Numeric)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignVariants')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignVariants')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignVariants_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignVariants')
    CampaignChannelMessages: Mapped[List['CampaignChannelMessages']] = relationship('CampaignChannelMessages', uselist=True, back_populates='CampaignVariants_')
    CampaignTargets: Mapped[List['CampaignTargets']] = relationship('CampaignTargets', uselist=True, back_populates='CampaignVariants_')


class ContactFieldConfigurations(Base):
    __tablename__ = 'ContactFieldConfigurations'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactFieldConfigurations_fk1'),
        ForeignKeyConstraint(['FieldId'], ['FieldConfigurations.FieldId'], onupdate='CASCADE', name='ContactFieldConfigurations_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='ContactFieldConfigurations_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='ContactFieldConfigurations_fk3'),
        PrimaryKeyConstraint('RecId', name='ContactFieldConfigurations_pk')
    )

    FieldId = mapped_column(String(20), nullable=False)
    Customfieldentity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    FieldName = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    IsEnabled = mapped_column(Boolean, server_default=text('true'))
    IsMandatory = mapped_column(Boolean, server_default=text('true'))
    PlaceHolder = mapped_column(String(50))
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='ContactFieldConfigurations')
    FieldConfigurations_: Mapped['FieldConfigurations'] = relationship('FieldConfigurations', back_populates='ContactFieldConfigurations')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='ContactFieldConfigurations_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='ContactFieldConfigurations')


class CustomFieldListValues(Base):
    __tablename__ = 'CustomFieldListValues'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldListValues_fk2'),
        ForeignKeyConstraint(['FieldId', 'OrganizationId'], ['CustomFields.FieldId', 'CustomFields.OrganizationId'], onupdate='CASCADE', name='CustomFieldListValues_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldListValues_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CustomFieldListValues_fk3'),
        PrimaryKeyConstraint('RecId', name='CustomFieldListValues_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FieldId = mapped_column(String(20))
    ValueId = mapped_column(String(20))
    ValueName = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CustomFieldListValues')
    CustomFields_: Mapped[Optional['CustomFields']] = relationship('CustomFields', back_populates='CustomFieldListValues')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CustomFieldListValues_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CustomFieldListValues')


class CustomFieldTranslations(Base):
    __tablename__ = 'CustomFieldTranslations'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldTranslations_fk2'),
        ForeignKeyConstraint(['FieldId', 'OrganizationId'], ['CustomFields.FieldId', 'CustomFields.OrganizationId'], onupdate='CASCADE', name='CustomFieldTranslations_fk0'),
        ForeignKeyConstraint(['LanguageId'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='CustomFieldTranslations_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldTranslations_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CustomFieldTranslations_fk4'),
        PrimaryKeyConstraint('RecId', name='CustomFieldTranslations_pk'),
        Index('CustomFieldTranslations_FieldId_index', 'FieldId', 'LanguageId', 'OrganizationId', unique=True)
    )

    FieldId = mapped_column(String(20), nullable=False)
    Label = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    LanguageId = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CustomFieldTranslations')
    CustomFields_: Mapped['CustomFields'] = relationship('CustomFields', back_populates='CustomFieldTranslations')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='CustomFieldTranslations')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CustomFieldTranslations_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CustomFieldTranslations')


class CustomFieldValues(Base):
    __tablename__ = 'CustomFieldValues'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldValues_fk2'),
        ForeignKeyConstraint(['FieldId', 'OrganizationId'], ['CustomFields.FieldId', 'CustomFields.OrganizationId'], onupdate='CASCADE', name='CustomFieldValues_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CustomFieldValues_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CustomFieldValues_fk3'),
        PrimaryKeyConstraint('RecId', name='CustomFieldValues_pk')
    )

    CustomFieldEntity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    FieldId = mapped_column(String(20), nullable=False)
    FieldValue = mapped_column(Text, nullable=False)
    FieldName = mapped_column(String(50), nullable=False)
    RefRecId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CustomFieldValues')
    CustomFields_: Mapped['CustomFields'] = relationship('CustomFields', back_populates='CustomFieldValues')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CustomFieldValues_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CustomFieldValues')


class DemographicFieldListValues(Base):
    __tablename__ = 'DemographicFieldListValues'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldListValues_fk2'),
        ForeignKeyConstraint(['FieldId'], ['Demographic.FieldId'], onupdate='CASCADE', name='DemographicFieldListValues_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldListValues_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='DemographicFieldListValues_fk3'),
        PrimaryKeyConstraint('RecId', name='DemographicFieldListValues_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    FieldId = mapped_column(String(20))
    ValueId = mapped_column(String(20))
    ValueName = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DemographicFieldListValues')
    Demographic_: Mapped[Optional['Demographic']] = relationship('Demographic', back_populates='DemographicFieldListValues')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DemographicFieldListValues_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='DemographicFieldListValues')


class DemographicFieldTranslations(Base):
    __tablename__ = 'DemographicFieldTranslations'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldTranslations_fk2'),
        ForeignKeyConstraint(['FieldId'], ['Demographic.FieldId'], onupdate='CASCADE', name='DemographicFieldTranslations_fk0'),
        ForeignKeyConstraint(['LanguageId'], ['GlobalLanguages.LanguageId'], onupdate='CASCADE', name='DemographicFieldTranslations_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldTranslations_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='DemographicFieldTranslations_fk4'),
        PrimaryKeyConstraint('RecId', name='DemographicFieldTranslations_pk')
    )

    FieldId = mapped_column(String(20), nullable=False)
    Label = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    LanguageId = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DemographicFieldTranslations')
    Demographic_: Mapped['Demographic'] = relationship('Demographic', back_populates='DemographicFieldTranslations')
    GlobalLanguages_: Mapped[Optional['GlobalLanguages']] = relationship('GlobalLanguages', back_populates='DemographicFieldTranslations')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DemographicFieldTranslations_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='DemographicFieldTranslations')


class DemographicFieldValues(Base):
    __tablename__ = 'DemographicFieldValues'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldValues_fk2'),
        ForeignKeyConstraint(['FieldId'], ['Demographic.FieldId'], onupdate='CASCADE', name='DemographicFieldValues_fk0'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='DemographicFieldValues_fk1'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='DemographicFieldValues_fk3'),
        PrimaryKeyConstraint('RecId', name='DemographicFieldValues_pk')
    )

    CustomFieldEntity = mapped_column(Enum('Contact', 'Association', 'Address', 'PersonalDetails', 'Associations', 'AlternativeContactInfo', 'StatusAndScoring', 'Users', 'ProjectManagement', 'CustomerSupport', 'SoftwareDevelopment', 'Marketing', 'HR', 'Content', 'Procurement', 'ToDoManagement', name='customfieldentity'), nullable=False)
    FieldId = mapped_column(String(20), nullable=False)
    FieldValue = mapped_column(Text, nullable=False)
    FieldName = mapped_column(String(50), nullable=False)
    RefRecId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='DemographicFieldValues')
    Demographic_: Mapped['Demographic'] = relationship('Demographic', back_populates='DemographicFieldValues')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='DemographicFieldValues_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='DemographicFieldValues')


class MessageQueue(Base):
    __tablename__ = 'MessageQueue'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='MessageQueue_fk0'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='MessageQueue_fk2'),
        PrimaryKeyConstraint('RecId', name='MessageQueue_pk'),
        UniqueConstraint('MessageId', name='MessageQueue_MessageId_key')
    )

    MessageId = mapped_column(String(200), nullable=False, server_default=text("('MSG-'::text || (nextval('messageid_seq'::regclass))::text)"))
    ScheduledDateTime = mapped_column(DateTime, nullable=False)
    Status = mapped_column('Status', String(100), nullable=False)
    EventType = mapped_column(String(100), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Payload = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Channel = mapped_column(String(250))
    DISMessageId = mapped_column(String(250))
    CampaignId = mapped_column(Integer)
    ContactId = mapped_column(Integer)

    Campaigns_: Mapped[Optional['Campaigns']] = relationship('Campaigns', back_populates='MessageQueue')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='MessageQueue')


class StatusSettings(Base):
    __tablename__ = 'StatusSettings'
    __table_args__ = (
        ForeignKeyConstraint(['BoardId'], ['Boards.RecId'], name='StatusSettings_fk2'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], name='StatusSettings_fk4'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], name='StatusSettings_fk5'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], name='StatusSettings_fk6'),
        ForeignKeyConstraint(['ShelfId'], ['Shelfs.RecId'], name='StatusSettings_fk1'),
        ForeignKeyConstraint(['StatusId'], ['Status.RecId'], name='StatusSettings_fk0'),
        PrimaryKeyConstraint('RecId', name='StatusSettings_pk'),
        UniqueConstraint('SettingId', name='StatusSettings_SettingId_key')
    )

    SettingId = mapped_column(String(20), nullable=False, server_default=text("('SET-'::text || (nextval('settingid_id_seq'::regclass))::text)"))
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    StatusId = mapped_column(Integer)
    BoardId = mapped_column(Integer)
    ShelfId = mapped_column(Integer)
    TargetStatus = mapped_column(String(250))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    AutomateMovement = mapped_column(Boolean, server_default=text('true'))

    Boards_: Mapped[Optional['Boards']] = relationship('Boards', back_populates='StatusSettings')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='StatusSettings')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='StatusSettings_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='StatusSettings')
    Shelfs_: Mapped[Optional['Shelfs']] = relationship('Shelfs', back_populates='StatusSettings')
    Status_: Mapped[Optional['Status']] = relationship('Status', back_populates='StatusSettings')


class Suppressions(Base):
    __tablename__ = 'Suppressions'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='Suppressions_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Suppressions_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Suppressions_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Suppressions_fk3'),
        PrimaryKeyConstraint('RecId', name='Suppressions_pk'),
        UniqueConstraint('SuppressionId', name='Suppressions_SuppressionId_key')
    )

    SuppressionId = mapped_column(String(20), nullable=False, server_default=text("('SUID-'::text || nextval('suppressionid_id_seq'::regclass))"))
    Type = mapped_column(Enum('Global', 'Campaign', name='suppressiontype'), nullable=False)
    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Voice', 'Inapp', 'Webhook', name='channeltype'), nullable=False)
    Pattern = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    CampaignId = mapped_column(Integer)
    Reason = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped[Optional['Campaigns']] = relationship('Campaigns', back_populates='Suppressions')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Suppressions')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Suppressions_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Suppressions')


class SurveyDesignVersions(Base):
    __tablename__ = 'SurveyDesignVersions'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyDesignVersions_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyDesignVersions_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SurveyDesignVersions_fk3'),
        ForeignKeyConstraint(['SurveyId'], ['Surveys.SurveyId'], onupdate='CASCADE', name='SurveyDesignVersions_fk0'),
        PrimaryKeyConstraint('RecId', name='SurveyDesignVersions_pk')
    )

    SurveyId = mapped_column(String(50), nullable=False)
    VersionNumber = mapped_column(Integer, nullable=False)
    Design = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    Comments = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SurveyDesignVersions')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SurveyDesignVersions_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='SurveyDesignVersions')
    Surveys_: Mapped['Surveys'] = relationship('Surveys', back_populates='SurveyDesignVersions')


class SurveyResponses(Base):
    __tablename__ = 'SurveyResponses'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyResponses_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyResponses_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SurveyResponses_fk3'),
        ForeignKeyConstraint(['SurveyId'], ['Surveys.SurveyId'], onupdate='CASCADE', name='SurveyResponses_fk0'),
        PrimaryKeyConstraint('RecId', name='SurveyResponses_pk')
    )

    SurveyId = mapped_column(String(50), nullable=False)
    ResponseData = mapped_column(JSONB, nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    Source = mapped_column(Text)
    ReferenceType = mapped_column(Text)
    ReferenceId = mapped_column(Text)
    RespondentId = mapped_column(String(50))
    RespondentDetails = mapped_column(JSONB)
    ContactId = mapped_column(String(20))
    SourceChannel = mapped_column(Text)
    SubmittedAt = mapped_column(DateTime)
    CreatedBy = mapped_column(String(120))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedBy = mapped_column(String(120))
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SurveyResponses')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SurveyResponses_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='SurveyResponses')
    Surveys_: Mapped['Surveys'] = relationship('Surveys', back_populates='SurveyResponses')


class SurveyStats(Base):
    __tablename__ = 'SurveyStats'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyStats_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='SurveyStats_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='SurveyStats_fk3'),
        ForeignKeyConstraint(['SurveyId'], ['Surveys.SurveyId'], onupdate='CASCADE', name='SurveyStats_fk0'),
        PrimaryKeyConstraint('RecId', name='SurveyStats_pk')
    )

    SurveyId = mapped_column(String(50), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    RecId = mapped_column(Integer)
    OrganizationId = mapped_column(Integer)
    TotalResponses = mapped_column(Integer, server_default=text('0'))
    CompletedResponses = mapped_column(Integer, server_default=text('0'))
    IncompleteResponses = mapped_column(Integer, server_default=text('0'))
    AvgCompletionTimeSeconds = mapped_column(Integer)
    MedianCompletionTimeSeconds = mapped_column(Integer)
    AvgRatingScore = mapped_column(Double(53))
    ResponseRate = mapped_column(Double(53))
    LastResponseAt = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='SurveyStats')
    UsersList1: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='SurveyStats_')
    Organization_: Mapped[Optional['Organization']] = relationship('Organization', back_populates='SurveyStats')
    Surveys_: Mapped['Surveys'] = relationship('Surveys', back_populates='SurveyStats')


class Tasks(Base):
    __tablename__ = 'Tasks'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Tasks_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Tasks_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Tasks_fk4'),
        ForeignKeyConstraint(['ShelfId'], ['Shelfs.RecId'], onupdate='CASCADE', name='Tasks_fk0'),
        PrimaryKeyConstraint('RecId', name='Tasks_pk'),
        UniqueConstraint('TaskId', name='Tasks_TaskId_key')
    )

    TaskId = mapped_column(String(20), nullable=False, server_default=text("('TASK-'::text || (nextval('taskid_id_seq'::regclass))::text)"))
    TaskName = mapped_column(String(250), nullable=False)
    Priority = mapped_column(Enum('Low', 'Medium', 'High', 'Urgent', name='priority'), nullable=False)
    AssignedTo = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    TaskData = mapped_column(JSONB)
    Notes = mapped_column(Text)
    ShowNotes = mapped_column(Boolean, server_default=text('false'))
    EstimatedHours = mapped_column(Numeric)
    ShelfId = mapped_column(Integer)
    StartDate = mapped_column(DateTime)
    DueDate = mapped_column(Date)
    TagId = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Status = mapped_column('Status', Integer)
    ParentTaskId = mapped_column(Integer)
    Dependent = mapped_column(Text)
    CardType = mapped_column(Integer)
    ShowChecklist = mapped_column(Boolean, server_default=text('false'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Tasks')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Tasks_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Tasks')
    Shelfs_: Mapped[Optional['Shelfs']] = relationship('Shelfs', back_populates='Tasks')
    CheckLists: Mapped[List['CheckLists']] = relationship('CheckLists', uselist=True, back_populates='Tasks_')
    Comments: Mapped[List['Comments']] = relationship('Comments', uselist=True, back_populates='Tasks_')
    TaskDocuments: Mapped[List['TaskDocuments']] = relationship('TaskDocuments', uselist=True, back_populates='Tasks_')
    TaskLogs: Mapped[List['TaskLogs']] = relationship('TaskLogs', uselist=True, back_populates='Tasks_')


class WorkFlowTrackingWorkItems(Base):
    __tablename__ = 'WorkFlowTrackingWorkItems'
    __table_args__ = (
        ForeignKeyConstraint(['ApproverId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk2'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk3'),
        ForeignKeyConstraint(['DelegatedApproverId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk5'),
        ForeignKeyConstraint(['WorkFlowTrackingId', 'OrganizationId'], ['WorkFlowTrackingTable.TrackingId', 'WorkFlowTrackingTable.OrganizationId'], onupdate='CASCADE', name='workFlowTrackingWorkItems_fk0'),
        PrimaryKeyConstraint('RecId', name='WorkFlowTrackingWorkItems_pk')
    )

    WorkFlowTrackingWorkItemId = mapped_column(String(20), nullable=False, server_default=text("('WIT-'::text || nextval('workflowtrackingworkitems_id_seq'::regclass))"))
    DelegationType = mapped_column(Enum('Escalated', 'Delegated', 'ReAssigned', 'None', name='delegationtype'), nullable=False)
    WorkFlowStatus = mapped_column(Enum('Created', 'Approved', 'Rejected', 'Cancelled', 'Escalated', 'Completed', name='workflowstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    WorkFlowTrackingId = mapped_column(String(20))
    StepId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    ApproverId = mapped_column(String(120))
    DelegatedApproverId = mapped_column(String(120))

    UsersList_: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[ApproverId, OrganizationId], back_populates='WorkFlowTrackingWorkItems')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkFlowTrackingWorkItems_')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[DelegatedApproverId, OrganizationId], back_populates='WorkFlowTrackingWorkItems1')
    UsersList3: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkFlowTrackingWorkItems2')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkFlowTrackingWorkItems')
    WorkFlowTrackingTable_: Mapped[Optional['WorkFlowTrackingTable']] = relationship('WorkFlowTrackingTable', back_populates='WorkFlowTrackingWorkItems')
    WorkflowTrackingHistory: Mapped[List['WorkflowTrackingHistory']] = relationship('WorkflowTrackingHistory', uselist=True, back_populates='WorkFlowTrackingWorkItems_')


class CampaignAKnowledgeBaseDocs(Base):
    __tablename__ = 'CampaignAKnowledgeBaseDocs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAKnowledgeBaseDocs_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignAKnowledgeBaseDocs_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignAKnowledgeBaseDocs_fk3'),
        ForeignKeyConstraint(['RefRecId'], ['CampaignKnowledgeBase.RecId'], onupdate='CASCADE', name='CampaignAKnowledgeBaseDocs_fk4'),
        PrimaryKeyConstraint('RecId', name='CampaignAKnowledgeBaseDocs_pk')
    )

    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Filepath = mapped_column(Text)
    FileUrl = mapped_column(Text)
    FileName = mapped_column(String(150))
    FileSize = mapped_column(Integer)
    RefRecId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignAKnowledgeBaseDocs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignAKnowledgeBaseDocs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignAKnowledgeBaseDocs')
    CampaignKnowledgeBase_: Mapped[Optional['CampaignKnowledgeBase']] = relationship('CampaignKnowledgeBase', back_populates='CampaignAKnowledgeBaseDocs')


class CampaignChannelMessages(Base):
    __tablename__ = 'CampaignChannelMessages'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignChannelMessages_fk0'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignChannelMessages_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignChannelMessages_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignChannelMessages_fk4'),
        ForeignKeyConstraint(['VariantId'], ['CampaignVariants.RecId'], onupdate='CASCADE', name='CampaignChannelMessages_fk1'),
        PrimaryKeyConstraint('RecId', name='CampaignChannelMessages_pk'),
        UniqueConstraint('MessageId', name='CampaignChannelMessages_MessageId_key')
    )

    MessageId = mapped_column(String(20), nullable=False, server_default=text("('CCID-'::text || nextval('messageid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    Channel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Voice', 'Inapp', 'Webhook', name='channeltype'), nullable=False)
    MessageType = mapped_column(Enum('Text', 'RICHText', 'Template', name='messagetype'), nullable=False)
    Content = mapped_column(JSONB, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    VariantId = mapped_column(Integer)
    TemplateId = mapped_column(Integer)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignChannelMessages')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignChannelMessages')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignChannelMessages_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignChannelMessages')
    CampaignVariants_: Mapped[Optional['CampaignVariants']] = relationship('CampaignVariants', back_populates='CampaignChannelMessages')


class CampaignTargets(Base):
    __tablename__ = 'CampaignTargets'
    __table_args__ = (
        ForeignKeyConstraint(['CampaignId'], ['Campaigns.RecId'], onupdate='CASCADE', name='CampaignTargets_fk0'),
        ForeignKeyConstraint(['ContactId'], ['Contacts.RecId'], name='CampaignTargets_fk2'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignTargets_fk3'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CampaignTargets_fk4'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CampaignTargets_fk5'),
        ForeignKeyConstraint(['VariantId'], ['CampaignVariants.RecId'], onupdate='CASCADE', name='CampaignTargets_fk1'),
        PrimaryKeyConstraint('RecId', name='CampaignTargets_pk'),
        UniqueConstraint('TargetsId', name='CampaignTargets_TargetsId_key')
    )

    TargetsId = mapped_column(String(20), nullable=False, server_default=text("('CTID-'::text || nextval('targetsid_id_seq'::regclass))"))
    CampaignId = mapped_column(Integer, nullable=False)
    PrefferedChannel = mapped_column(Enum('Email', 'SMS', 'WhatsApp', 'Push', 'Voice', 'Inapp', 'Webhook', name='channeltype'), nullable=False)
    ContactId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    VariantId = mapped_column(Integer)
    ContactName = mapped_column(Text)
    ContactPlaceholder = mapped_column(JSONB)
    ActiveChannels = mapped_column(JSONB)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    Campaigns_: Mapped['Campaigns'] = relationship('Campaigns', back_populates='CampaignTargets')
    Contacts_: Mapped['Contacts'] = relationship('Contacts', back_populates='CampaignTargets')
    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CampaignTargets')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CampaignTargets_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CampaignTargets')
    CampaignVariants_: Mapped[Optional['CampaignVariants']] = relationship('CampaignVariants', back_populates='CampaignTargets')


class CheckLists(Base):
    __tablename__ = 'CheckLists'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CheckLists_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='CheckLists_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='CheckLists_fk3'),
        ForeignKeyConstraint(['TaskId'], ['Tasks.RecId'], onupdate='CASCADE', name='CheckLists_fk0'),
        PrimaryKeyConstraint('RecId', name='CheckLists_pk'),
        UniqueConstraint('CheckListId', name='CheckLists_CheckListId_key')
    )

    CheckListId = mapped_column(String(20), nullable=False, server_default=text("('CLI-'::text || (nextval('checklistid_id_seq'::regclass))::text)"))
    TaskId = mapped_column(Integer, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    Status = mapped_column('Status', Boolean, server_default=text('false'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='CheckLists')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='CheckLists_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='CheckLists')
    Tasks_: Mapped['Tasks'] = relationship('Tasks', back_populates='CheckLists')


class Comments(Base):
    __tablename__ = 'Comments'
    __table_args__ = (
        ForeignKeyConstraint(['CommentedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Comments_fk1'),
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Comments_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='Comments_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='Comments_fk4'),
        ForeignKeyConstraint(['TaskId'], ['Tasks.RecId'], onupdate='CASCADE', name='Comments_fk0'),
        PrimaryKeyConstraint('RecId', name='Comments_pk'),
        UniqueConstraint('CommentId', name='Comments_CommentId_key')
    )

    CommentId = mapped_column(String(20), nullable=False, server_default=text("('COI-'::text || (nextval('commentid_id_seq'::regclass))::text)"))
    TaskId = mapped_column(Integer, nullable=False)
    CommentedBy = mapped_column(String(120), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Comment = mapped_column(Text)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CommentedBy, OrganizationId], back_populates='Comments')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='Comments_')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='Comments1')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='Comments')
    Tasks_: Mapped['Tasks'] = relationship('Tasks', back_populates='Comments')


class TaskDocuments(Base):
    __tablename__ = 'TaskDocuments'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TaskDocuments_fk1'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TaskDocuments_fk2'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='TaskDocuments_fk3'),
        ForeignKeyConstraint(['TaskId'], ['Tasks.RecId'], onupdate='CASCADE', name='TaskDocuments_fk0'),
        PrimaryKeyConstraint('RecId', name='TaskDocuments_pk'),
        UniqueConstraint('AttachementId', name='TaskDocuments_AttachementId_key')
    )

    AttachementId = mapped_column(String(20), nullable=False, server_default=text("('ATC-'::text || (nextval('attachementid_id_seq'::regclass))::text)"))
    TaskId = mapped_column(Integer, nullable=False)
    FileType = mapped_column(String(50), nullable=False)
    FilePath = mapped_column(Text, nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    ShowAttachment = mapped_column(Boolean, server_default=text('false'))
    FileSize = mapped_column(String(20))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='TaskDocuments')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='TaskDocuments_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='TaskDocuments')
    Tasks_: Mapped['Tasks'] = relationship('Tasks', back_populates='TaskDocuments')


class TaskLogs(Base):
    __tablename__ = 'TaskLogs'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TaskLogs_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TaskLogs_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='TaskLogs_fk4'),
        ForeignKeyConstraint(['ShelfId'], ['Shelfs.RecId'], onupdate='CASCADE', name='TaskLogs_fk0'),
        ForeignKeyConstraint(['TaskId'], ['Tasks.RecId'], onupdate='CASCADE', name='TaskLogs_fk5'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='TaskLogs_fk1'),
        PrimaryKeyConstraint('RecId', name='TaskLogs_pk'),
        UniqueConstraint('LogId', name='TaskLogs_LogId_key')
    )

    LogId = mapped_column(String(20), nullable=False, server_default=text("('LOG-'::text || (nextval('logid_id_seq'::regclass))::text)"))
    ShelfId = mapped_column(Integer, nullable=False)
    UserId = mapped_column(String(120), nullable=False)
    IpAddress = mapped_column(String(30), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    Description = mapped_column(String(300))
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)
    IsActive = mapped_column(Boolean, server_default=text('true'))
    TaskId = mapped_column(Integer)
    ActionType = mapped_column(Enum('TaskCreated', 'TaskUpdated', 'TaskDeleted', 'TaskReopened', 'StatusChanged', 'TaskMoved', 'AssignedToUser', 'UnassignedUser', 'AssignmentUpdated', 'DueDateChanged', 'StartDateChanged', 'EstimatedHoursChanged', 'PriorityChanged', 'ChecklistAdded', 'ChecklistUpdated', 'ChecklistRemoved', 'AttachmentAdded', 'AttachmentRemoved', 'CommentAdded', 'CommentUpdated', 'CommentDeleted', 'TagAdded', 'TagRemoved', 'TagsUpdated', 'CardTypeChanged', name='actiontype'))

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='TaskLogs')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='TaskLogs_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='TaskLogs')
    Shelfs_: Mapped['Shelfs'] = relationship('Shelfs', back_populates='TaskLogs')
    Tasks_: Mapped[Optional['Tasks']] = relationship('Tasks', back_populates='TaskLogs')
    UsersList2: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='TaskLogs1')


class WorkflowTrackingHistory(Base):
    __tablename__ = 'WorkflowTrackingHistory'
    __table_args__ = (
        ForeignKeyConstraint(['CreatedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTrackingHistory_fk2'),
        ForeignKeyConstraint(['ModifiedBy', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTrackingHistory_fk3'),
        ForeignKeyConstraint(['OrganizationId'], ['Organization.OrganizationId'], onupdate='CASCADE', name='WorkflowTrackingHistory_fk4'),
        ForeignKeyConstraint(['UserId', 'OrganizationId'], ['UsersList.UserId', 'UsersList.OrganizationId'], onupdate='CASCADE', name='WorkflowTrackingHistory_fk1'),
        ForeignKeyConstraint(['WorkItemTrackingId'], ['WorkFlowTrackingWorkItems.RecId'], onupdate='CASCADE', name='WorkflowTrackingHistory_fk0'),
        PrimaryKeyConstraint('RecId', name='WorkflowTrackingHistory_pk')
    )

    WorkItemTrackingId = mapped_column(Integer, nullable=False)
    Action = mapped_column(Enum('Created', 'Approved', 'Rejected', 'Cancelled', 'Escalated', 'Completed', name='workflowstatus'), nullable=False)
    CreatedBy = mapped_column(String(120), nullable=False)
    ModifiedBy = mapped_column(String(120), nullable=False)
    OrganizationId = mapped_column(Integer, nullable=False)
    RecId = mapped_column(Integer)
    UserId = mapped_column(String(120))
    Comment = mapped_column(Text)
    ActionDateTime = mapped_column(DateTime)
    CreatedDatetime = mapped_column(DateTime)
    ModifiedDatetime = mapped_column(DateTime)

    UsersList_: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[CreatedBy, OrganizationId], back_populates='WorkflowTrackingHistory')
    UsersList1: Mapped['UsersList'] = relationship('UsersList', foreign_keys=[ModifiedBy, OrganizationId], back_populates='WorkflowTrackingHistory_')
    Organization_: Mapped['Organization'] = relationship('Organization', back_populates='WorkflowTrackingHistory')
    UsersList2: Mapped[Optional['UsersList']] = relationship('UsersList', foreign_keys=[UserId, OrganizationId], back_populates='WorkflowTrackingHistory1')
    WorkFlowTrackingWorkItems_: Mapped['WorkFlowTrackingWorkItems'] = relationship('WorkFlowTrackingWorkItems', back_populates='WorkflowTrackingHistory')
