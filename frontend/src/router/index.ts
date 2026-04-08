import { createRouter, createWebHistory } from "vue-router";

import CompanyManagementView from "../views/CompanyManagementView.vue";
import ContentPipelineView from "../views/ContentPipelineView.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "content-pipeline",
      component: ContentPipelineView,
    },
    {
      path: "/companies",
      name: "company-management",
      component: CompanyManagementView,
    },
  ],
});
