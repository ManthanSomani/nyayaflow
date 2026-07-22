import { CourtCase } from '../types';
import { analyzeCase, generateAgreement } from './api';

export const analyzeCaseWithAI = async (caseData: Partial<CourtCase>) => analyzeCase(caseData);

export const generateMediationAgreement = async (caseData: CourtCase, notes = '') => {
  try {
    const result = await generateAgreement(caseData, notes);
    return result.text;
  } catch (error) {
    console.error('Agreement generation error:', error);
    return 'Agreement generation is temporarily unavailable. Please retry after checking the API connection.';
  }
};
