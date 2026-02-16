<template>
  <div>
    <div class="header">
      <div>
        <h2>系统概览</h2>
        <p style="color: var(--muted);">课程与达成度整体视图</p>
      </div>
    </div>
    <div class="grid cards">
      <div class="card glow">
        <div class="badge">课程</div>
        <h3>{{ stats.course_count }}</h3>
      </div>
      <div class="card glow">
        <div class="badge">目标</div>
        <h3>{{ stats.goal_count }}</h3>
      </div>
      <div class="card glow">
        <div class="badge">考核项</div>
        <h3>{{ stats.assessment_count }}</h3>
      </div>
      <div class="card glow">
        <div class="badge">学生</div>
        <h3>{{ stats.student_count }}</h3>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api";

const stats = ref({
  course_count: 0,
  goal_count: 0,
  assessment_count: 0,
  student_count: 0
});

onMounted(async () => {
  const resp = await api.get("dashboard/");
  stats.value = resp.data;
});
</script>
