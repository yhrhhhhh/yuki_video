<script setup lang="ts">
import { computed } from "vue";

import type { CompanySummary } from "../types/company";

const props = defineProps<{
  companies: CompanySummary[];
  selectedCompanyId: string;
}>();

const emit = defineEmits<{
  change: [value: string];
}>();

const selectedCompany = computed(() =>
  props.companies.find((company) => company.id === props.selectedCompanyId) ?? null,
);
</script>

<template>
  <section class="panel">
    <h2 class="panel-title">公司信息</h2>
    <div class="field">
      <label for="company-select">选择公司</label>
      <select
        id="company-select"
        :value="selectedCompanyId"
        @change="emit('change', ($event.target as HTMLSelectElement).value)"
      >
        <option value="">请选择公司</option>
        <option v-for="company in companies" :key="company.id" :value="company.id">
          {{ company.name }}
        </option>
      </select>
    </div>

    <div v-if="selectedCompany" class="muted">
      <p>
        行业：{{ selectedCompany.industry }}<br />
        语气：{{ selectedCompany.brand_tone }}<br />
        受众：{{ selectedCompany.target_audience }}
      </p>
    </div>

    <div class="section-divider"></div>
    <div class="button-row">
      <RouterLink
        class="secondary-button link-button"
        :to="{
          name: 'company-management',
          query: selectedCompanyId ? { companyId: selectedCompanyId } : {},
        }"
      >
        公司管理
      </RouterLink>
    </div>
  </section>
</template>
