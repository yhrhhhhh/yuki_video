<script setup lang="ts">
import axios from "axios";
import { computed, onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import {
  createCompany,
  deleteCompany,
  deleteCompanyAsset,
  fetchCompanies,
  fetchCompanyProfile,
  updateCompany,
  uploadCompanyAssets,
} from "../api/companyApi";
import type {
  CompanyAsset,
  CompanyProfile,
  CompanySummary,
  CreateCompanyRequest,
  UpdateCompanyRequest,
} from "../types/company";

const route = useRoute();
const router = useRouter();

const companies = ref<CompanySummary[]>([]);
const selectedCompanyId = ref("");
const currentCompany = ref<CompanyProfile | null>(null);
const isSaving = ref(false);
const isUploading = ref(false);
const isDeleting = ref(false);
const errorMessage = ref("");
const successMessage = ref("");
const brokenPreviewMap = ref<Record<string, boolean>>({});

const form = reactive<CreateCompanyRequest>({
  name: "",
  industry: "",
  brand_tone: "",
  target_audience: "",
  brand_positioning: "",
  product_selling_points: "",
  prohibited_terms: "",
});

const isNewCompany = computed(() => !selectedCompanyId.value);
const canSubmit = computed(() =>
  Boolean(
    form.name.trim() &&
      form.industry.trim() &&
      form.brand_tone.trim() &&
      form.target_audience.trim(),
  ),
);

onMounted(async () => {
  await reloadCompanies();
  const queryCompanyId = typeof route.query.companyId === "string" ? route.query.companyId : "";
  const initialCompanyId = queryCompanyId || companies.value[0]?.id || "";
  if (initialCompanyId) {
    await selectCompany(initialCompanyId);
    return;
  }
  startCreate();
});

async function reloadCompanies(): Promise<void> {
  companies.value = await fetchCompanies();
}

function populateForm(company: CompanyProfile | null): void {
  form.name = company?.name ?? "";
  form.industry = company?.industry ?? "";
  form.brand_tone = company?.brand_tone ?? "";
  form.target_audience = company?.target_audience ?? "";
  form.brand_positioning = company?.brand_positioning ?? "";
  form.product_selling_points = company?.product_selling_points ?? "";
  form.prohibited_terms = company?.prohibited_terms ?? "";
}

function markPreviewBroken(assetId: string): void {
  brokenPreviewMap.value = {
    ...brokenPreviewMap.value,
    [assetId]: true,
  };
}

function clearPreviewBroken(assetId: string): void {
  if (!brokenPreviewMap.value[assetId]) {
    return;
  }

  const nextMap = { ...brokenPreviewMap.value };
  delete nextMap[assetId];
  brokenPreviewMap.value = nextMap;
}

async function selectCompany(companyId: string): Promise<void> {
  errorMessage.value = "";
  successMessage.value = "";
  selectedCompanyId.value = companyId;
  currentCompany.value = await fetchCompanyProfile(companyId);
  populateForm(currentCompany.value);
  await router.replace({ name: "company-management", query: { companyId } });
}

function startCreate(): void {
  errorMessage.value = "";
  successMessage.value = "";
  selectedCompanyId.value = "";
  currentCompany.value = null;
  populateForm(null);
  router.replace({ name: "company-management" });
}

async function saveCompany(): Promise<void> {
  if (!canSubmit.value || isSaving.value) {
    return;
  }

  isSaving.value = true;
  errorMessage.value = "";
  successMessage.value = "";

  try {
    const payload: UpdateCompanyRequest = { ...form };
    const company = isNewCompany.value
      ? await createCompany(payload)
      : await updateCompany(selectedCompanyId.value, payload);
    await reloadCompanies();
    await selectCompany(company.id);
    successMessage.value = isNewCompany.value ? `已创建公司：${company.name}` : `已更新公司：${company.name}`;
  } catch (error) {
    errorMessage.value = toErrorMessage(error, isNewCompany.value ? "创建公司失败。" : "更新公司失败。");
  } finally {
    isSaving.value = false;
  }
}

async function removeCompany(): Promise<void> {
  if (!selectedCompanyId.value || isDeleting.value) {
    return;
  }
  if (!window.confirm("删除公司后，公司素材也会一起删除。确定继续吗？")) {
    return;
  }

  isDeleting.value = true;
  errorMessage.value = "";
  successMessage.value = "";

  try {
    await deleteCompany(selectedCompanyId.value);
    await reloadCompanies();
    successMessage.value = "公司已删除。";
    const nextCompanyId = companies.value[0]?.id || "";
    if (nextCompanyId) {
      await selectCompany(nextCompanyId);
    } else {
      startCreate();
    }
  } catch (error) {
    errorMessage.value = toErrorMessage(error, "删除公司失败。");
  } finally {
    isDeleting.value = false;
  }
}

async function handleAssetUpload(event: Event): Promise<void> {
  const target = event.target as HTMLInputElement;
  const fileList = target.files ? Array.from(target.files) : [];
  if (!selectedCompanyId.value || fileList.length === 0 || isUploading.value) {
    return;
  }

  isUploading.value = true;
  errorMessage.value = "";
  successMessage.value = "";

  try {
    currentCompany.value = await uploadCompanyAssets(selectedCompanyId.value, fileList);
    successMessage.value = `已上传 ${fileList.length} 个素材。`;
  } catch (error) {
    errorMessage.value = toErrorMessage(error, "上传素材失败。");
  } finally {
    isUploading.value = false;
    target.value = "";
  }
}

async function removeAsset(asset: CompanyAsset): Promise<void> {
  if (!selectedCompanyId.value) {
    return;
  }

  errorMessage.value = "";
  successMessage.value = "";
  try {
    currentCompany.value = await deleteCompanyAsset(selectedCompanyId.value, asset.id);
    successMessage.value = `已删除素材：${asset.original_filename}`;
  } catch (error) {
    errorMessage.value = toErrorMessage(error, "删除素材失败。");
  }
}

function toErrorMessage(error: unknown, fallbackMessage: string): string {
  if (axios.isAxiosError<{ detail?: string }>(error)) {
    return error.response?.data?.detail ?? fallbackMessage;
  }
  return fallbackMessage;
}
</script>

<template>
  <main class="page-shell">
    <header class="page-header">
      <div>
        <h1 style="margin: 0 0 8px">公司管理</h1>
    <p class="muted" style="margin: 0">集中维护公司资料与品牌参考素材，供脚本与即梦生成统一复用。</p>
      </div>
      <div class="page-actions">
        <RouterLink class="secondary-button link-button" :to="{ name: 'content-pipeline' }">
          返回工作台
        </RouterLink>
        <button class="primary-button" @click="startCreate">新建公司</button>
      </div>
    </header>

    <div class="management-grid">
      <section class="panel">
        <h2 class="panel-title">公司列表</h2>
        <div class="company-list">
          <button
            v-for="company in companies"
            :key="company.id"
            class="company-list-item"
            :class="{ 'is-active': company.id === selectedCompanyId }"
            @click="selectCompany(company.id)"
          >
            <strong>{{ company.name }}</strong>
            <span class="muted">{{ company.industry }}</span>
          </button>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <div>
            <h2 class="panel-title">{{ isNewCompany ? "新建公司" : "编辑公司" }}</h2>
            <p class="muted" style="margin: 0">
              {{ isNewCompany ? "先保存基本资料，再上传图片和视频素材。" : "更新公司资料后，生成任务会自动带入公司素材。" }}
            </p>
          </div>
          <button
            v-if="!isNewCompany"
            class="danger-button"
            :disabled="isDeleting"
            @click="removeCompany"
          >
            {{ isDeleting ? "删除中..." : "删除公司" }}
          </button>
        </div>

        <div class="field">
          <label for="company-name">公司名称</label>
          <input id="company-name" v-model="form.name" placeholder="如：星澜科技" />
        </div>
        <div class="field">
          <label for="company-industry">所属行业</label>
          <input id="company-industry" v-model="form.industry" placeholder="如：AI SaaS" />
        </div>
        <div class="field">
          <label for="company-tone">品牌语气</label>
          <input id="company-tone" v-model="form.brand_tone" placeholder="如：专业、可信、增长导向" />
        </div>
        <div class="field">
          <label for="company-audience">目标受众</label>
          <input id="company-audience" v-model="form.target_audience" placeholder="如：企业市场负责人" />
        </div>
        <div class="field">
          <label for="company-positioning">品牌定位</label>
          <textarea
            id="company-positioning"
            v-model="form.brand_positioning"
            rows="3"
            placeholder="一句话说明公司提供什么价值"
          />
        </div>
        <div class="field">
          <label for="company-selling-points">产品卖点</label>
          <textarea
            id="company-selling-points"
            v-model="form.product_selling_points"
            rows="3"
            placeholder="如：提效、自动化、品牌一致性"
          />
        </div>
        <div class="field">
          <label for="company-prohibited-terms">禁用表达</label>
          <textarea
            id="company-prohibited-terms"
            v-model="form.prohibited_terms"
            rows="3"
            placeholder="如：绝对化承诺、夸大收益"
          />
        </div>

        <p v-if="errorMessage" class="feedback-text is-error">{{ errorMessage }}</p>
        <p v-if="successMessage" class="feedback-text is-success">{{ successMessage }}</p>

        <div class="button-row" style="margin-bottom: 24px">
          <button class="primary-button" :disabled="!canSubmit || isSaving" @click="saveCompany">
            {{ isSaving ? "保存中..." : isNewCompany ? "创建公司" : "保存修改" }}
          </button>
        </div>

        <div class="section-divider"></div>

        <div class="panel-header">
          <div>
            <h3 class="panel-subtitle" style="margin-bottom: 4px">品牌参考素材</h3>
            <p class="muted" style="margin: 0">支持多张图片和多个视频，生成时会自动写入即梦提示词。</p>
          </div>
          <label class="secondary-button link-button" :class="{ 'is-disabled': isNewCompany || isUploading }">
            {{ isUploading ? "上传中..." : "上传素材" }}
            <input
              style="display: none"
              type="file"
              multiple
              accept="image/*,video/*"
              :disabled="isNewCompany || isUploading"
              @change="handleAssetUpload"
            />
          </label>
        </div>

        <div v-if="currentCompany?.assets.length" class="asset-grid">
          <article v-for="asset in currentCompany.assets" :key="asset.id" class="asset-card">
            <div class="asset-preview">
              <div
                v-if="brokenPreviewMap[asset.id] || !asset.file_url"
                class="asset-fallback muted"
              >
                预览失败
              </div>
              <img
                v-else-if="asset.asset_type === 'image' && asset.file_url"
                :src="asset.file_url"
                :alt="asset.original_filename"
                @error="markPreviewBroken(asset.id)"
                @load="clearPreviewBroken(asset.id)"
              />
              <video
                v-else-if="asset.file_url"
                :src="asset.file_url"
                controls
                preload="metadata"
                @error="markPreviewBroken(asset.id)"
                @loadeddata="clearPreviewBroken(asset.id)"
              ></video>
            </div>
            <div class="asset-meta">
              <strong>{{ asset.original_filename }}</strong>
              <span class="status-badge">{{ asset.asset_type === "image" ? "图片" : "视频" }}</span>
            </div>
            <button class="ghost-button" @click="removeAsset(asset)">删除素材</button>
          </article>
        </div>
        <div v-else class="empty-state">
          <p class="muted">还没有上传素材。先保存公司，再上传图片或视频作为品牌参考。</p>
        </div>
      </section>
    </div>
  </main>
</template>
