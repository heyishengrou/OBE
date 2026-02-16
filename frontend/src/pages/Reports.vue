<template>
  <div>
    <div class="header">
      <div>
        <h2>报表</h2>
        <p style="color: var(--muted);">课程目标达成度汇总</p>
      </div>
    </div>

    <div class="card" style="margin-bottom: 20px;">
      <label>选择课程</label>
      <select class="input" v-model="selected" @change="loadReport">
        <option v-for="c in courses" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
    </div>

    <div class="card" v-if="report">
      <h3>{{ report.course }}</h3>
      <table class="table">
        <thead><tr><th>目标</th><th>平均达成度</th><th>阈值</th></tr></thead>
        <tbody>
          <tr v-for="row in report.data" :key="row.goal_id">
            <td>{{ row.goal_code }} - {{ row.goal_name }}</td>
            <td>{{ row.avg }}%</td>
            <td>{{ row.threshold }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api";

const courses = ref([]);
const selected = ref("");
const report = ref(null);

const load = async () => {
  courses.value = await api.get("courses/").then(r => r.data);
  if (courses.value.length) {
    selected.value = courses.value[0].id;
    await loadReport();
  }
};

const loadReport = async () => {
  if (!selected.value) return;
  report.value = await api.get(`reports/course/${selected.value}/`).then(r => r.data);
};

onMounted(load);
</script>
