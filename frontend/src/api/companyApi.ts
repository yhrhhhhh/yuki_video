import { httpClient } from "./http";
import type {
  CompanyProfile,
  CompanySummary,
  CreateCompanyRequest,
  UpdateCompanyRequest,
} from "../types/company";

interface CompanyListResponse {
  items: CompanySummary[];
}

export async function createCompany(payload: CreateCompanyRequest): Promise<CompanyProfile> {
  const { data } = await httpClient.post<CompanyProfile>("/companies", payload);
  return data;
}

export async function fetchCompanies(): Promise<CompanySummary[]> {
  const { data } = await httpClient.get<CompanyListResponse>("/companies");
  return data.items;
}

export async function fetchCompanyProfile(companyId: string): Promise<CompanyProfile> {
  const { data } = await httpClient.get<CompanyProfile>(`/companies/${companyId}`);
  return data;
}

export async function updateCompany(
  companyId: string,
  payload: UpdateCompanyRequest,
): Promise<CompanyProfile> {
  const { data } = await httpClient.put<CompanyProfile>(`/companies/${companyId}`, payload);
  return data;
}

export async function deleteCompany(companyId: string): Promise<void> {
  await httpClient.delete(`/companies/${companyId}`);
}

export async function uploadCompanyAssets(
  companyId: string,
  files: File[],
): Promise<CompanyProfile> {
  const formData = new FormData();
  for (const file of files) {
    formData.append("files", file);
  }
  const { data } = await httpClient.post<CompanyProfile>(`/companies/${companyId}/assets`, formData);
  return data;
}

export async function deleteCompanyAsset(
  companyId: string,
  assetId: string,
): Promise<CompanyProfile> {
  const { data } = await httpClient.delete<CompanyProfile>(`/companies/${companyId}/assets/${assetId}`);
  return data;
}
