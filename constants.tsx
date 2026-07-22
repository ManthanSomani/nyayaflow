
import { CaseType, CourtCase, CaseStatus } from './types';
import { createCase as createCaseApi, listCases, resetCases, updateCase as updateCaseApi } from './services/api';

export const CASE_TYPES = [
  CaseType.CIVIL,
  CaseType.CRIMINAL,
  CaseType.FAMILY,
  CaseType.TRAFFIC,
  CaseType.CONSUMER
];

const NAMES = ["Demo Petitioner A", "Demo Petitioner B", "Demo Petitioner C", "Demo Respondent A", "Demo Respondent B"];

const seededNumber = (seed: number) => {
  const value = Math.sin(seed * 12.9898) * 43758.5453;
  return value - Math.floor(value);
};

// Deterministic portfolio-demo case generator.
export const createMockCase = (index: number, status: CaseStatus = CaseStatus.FILED): CourtCase => {
  const type = CASE_TYPES[index % CASE_TYPES.length];
  const ageDays = Math.floor(seededNumber(index + 1) * 1450) + 50;
  const claimAmount = Math.floor(seededNumber(index + 2) * 999000) + 1000;
  const witnessRequired = seededNumber(index + 3) > 0.5;
  const reliability = 0.3 + seededNumber(index + 4) * 0.65;
  const adjournments = Math.floor(seededNumber(index + 5) * 12);
  
  const settlementProb = (type === CaseType.CIVIL || type === CaseType.CONSUMER) && claimAmount < 100000 ? 0.85 : 0.25;
  const delayProb = (reliability < 0.5 || witnessRequired || adjournments > 5) ? 0.75 : 0.25;
  const duration = (type === CaseType.CRIMINAL) ? 45 : 15 + Math.floor(seededNumber(index + 11) * 20);

  const descriptions: Record<CaseType, string> = {
    [CaseType.CIVIL]: "Property dispute regarding land ownership and boundary encroachment.",
    [CaseType.CRIMINAL]: "Alleged theft and criminal trespass involving unauthorized entry.",
    [CaseType.FAMILY]: "Matrimonial dispute involving maintenance claims and custody.",
    [CaseType.TRAFFIC]: "Traffic violation involving collision and public property damage.",
    [CaseType.CONSUMER]: "Complaint regarding defective electronic goods and service deficiency."
  };

  return {
    id: `NF/2025/DL/${5000 + index}`,
    type,
    description: descriptions[type] || "Standard legal proceeding following filed complaint.",
    filingYear: 2025 - Math.floor(ageDays / 365),
    ageDays,
    claimAmount,
    previousAdjournments: adjournments,
    lawyerExperienceYears: Math.floor(seededNumber(index + 6) * 30),
    lawyerReliability: reliability,
    opposingLawyerReliability: 0.3 + seededNumber(index + 7) * 0.65,
    witnessRequired,
    policeReportPending: type === CaseType.CRIMINAL && seededNumber(index + 8) > 0.7,
    documentCompleteness: 0.5 + seededNumber(index + 9) * 0.5,
    workloadToday: 50 + Math.floor(seededNumber(index + 10) * 50),
    status: status,
    petitioner: NAMES[index % NAMES.length],
    respondent: NAMES[(index + 2) % NAMES.length],
    settlementProbability: settlementProb,
    delayProbability: delayProb,
    estimatedDurationMinutes: duration,
    priorityScore: 0
  };
};

export const generateInitialCases = (): CourtCase[] => {
  return Array.from({ length: 25 }, (_, i) => {
    const status = i < 5 ? CaseStatus.FILED : (i < 15 ? CaseStatus.SCHEDULED : CaseStatus.MEDIATION);
    return createMockCase(i, status);
  });
};

export const MOCK_CASES: CourtCase[] = generateInitialCases();

export const getStoredCases = (): CourtCase[] => {
  const stored = localStorage.getItem('nyayaFlowCases');
  if (stored) return JSON.parse(stored);
  localStorage.setItem('nyayaFlowCases', JSON.stringify(MOCK_CASES));
  return MOCK_CASES;
};

// Add a single case to the persistent store
export const hydrateStoredCases = async (): Promise<CourtCase[]> => {
  const cases = await listCases();
  localStorage.setItem('nyayaFlowCases', JSON.stringify(cases));
  return cases;
};

export const addStoredCase = (newCase: CourtCase) => {
  const cases = getStoredCases();
  cases.push(newCase);
  localStorage.setItem('nyayaFlowCases', JSON.stringify(cases));
  void createCaseApi(newCase).then(hydrateStoredCases).catch((error) => console.error('Case sync failed', error));
};

export const updateStoredCase = (updatedCase: CourtCase) => {
  const cases = getStoredCases();
  const index = cases.findIndex(c => c.id === updatedCase.id);
  if (index !== -1) {
    cases[index] = updatedCase;
    localStorage.setItem('nyayaFlowCases', JSON.stringify(cases));
    void updateCaseApi(updatedCase.id, updatedCase.status).catch((error) => console.error('Case update sync failed', error));
  }
};

// Reset the cache while the API restores the deterministic seed set.
export const resetStoredCases = () => {
  localStorage.setItem('nyayaFlowCases', JSON.stringify(MOCK_CASES));
  void resetCases().then(hydrateStoredCases).catch((error) => console.error('Case reset sync failed', error));
};
