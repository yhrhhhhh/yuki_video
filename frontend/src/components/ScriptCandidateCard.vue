<script setup lang="ts">
import type { ScriptCandidate } from "../types/script";

defineProps<{
  candidate: ScriptCandidate;
  selected: boolean;
  disabled: boolean;
}>();

const emit = defineEmits<{
  select: [candidateId: string];
}>();
</script>

<template>
  <article class="candidate-card" :class="{ 'is-selected': selected }">
    <h3>{{ candidate.title }}</h3>
    <p class="muted">{{ candidate.hook }}</p>
    <p>{{ candidate.script_content }}</p>
    <p class="muted">画面建议：{{ candidate.visual_suggestion }}</p>
    <button class="secondary-button" :disabled="disabled" @click="emit('select', candidate.id)">
      选择并编辑
    </button>
  </article>
</template>
