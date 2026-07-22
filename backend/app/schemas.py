from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    role: str
    id_number: str = Field(min_length=3, max_length=80)
    mobile: str = Field(min_length=8, max_length=20)


class UserResponse(BaseModel):
    display_name: str
    role: str
    id_number: str


class LoginResponse(BaseModel):
    token: str
    user: UserResponse


class CaseBase(BaseModel):
    type: str
    description: str = Field(min_length=10, max_length=4000)
    filingYear: int
    ageDays: int = Field(ge=0)
    claimAmount: float = Field(ge=0)
    previousAdjournments: int = Field(ge=0, default=0)
    lawyerReliability: float = Field(ge=0, le=1, default=0.8)
    witnessRequired: bool = False
    policeReportPending: bool = False
    documentCompleteness: float = Field(ge=0, le=1, default=0.8)
    status: str = "Filed"
    petitioner: str = Field(min_length=2, max_length=120)
    respondent: str = Field(min_length=2, max_length=120)


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    status: str


class CaseResponse(CaseBase):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    id: str
    settlementProbability: float
    delayProbability: float
    estimatedDurationMinutes: int
    priorityScore: float
    lawyerExperienceYears: int = 0
    opposingLawyerReliability: float = 0.8
    workloadToday: int = 50


class AgreementRequest(BaseModel):
    case: CaseResponse
    notes: str = Field(default="", max_length=4000)
