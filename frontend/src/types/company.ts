import type { MediaType } from "./media";

export interface CompanySummary {
  id: string;
  name: string;
  industry: string;
  brand_tone: string;
  target_audience: string;
}

export interface CompanyAsset {
  id: string;
  asset_type: MediaType;
  original_filename: string;
  storage_path: string;
  file_url?: string | null;
}

export interface CompanyProfile extends CompanySummary {
  brand_positioning?: string | null;
  product_selling_points?: string | null;
  prohibited_terms?: string | null;
  assets: CompanyAsset[];
}

export interface CreateCompanyRequest {
  name: string;
  industry: string;
  brand_tone: string;
  target_audience: string;
  brand_positioning?: string;
  product_selling_points?: string;
  prohibited_terms?: string;
}

export interface UpdateCompanyRequest extends CreateCompanyRequest {}
