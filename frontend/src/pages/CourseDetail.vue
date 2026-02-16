<template>
  <div>
    <div class="header">
      <div>
        <h2>{{ course?.name }}</h2>
        <p style="color: var(--muted);">课程目标与考核配置</p>
      </div>
      <div>
        <button class="button" @click="calc">计算达成度</button>
      </div>
    </div>

    <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));">
      <div class="card">
        <h3>成绩导入</h3>
        <input type="file" class="input" @change="onFile" />
        <button class="button" style="margin-top: 10px;" @click="importScores">导入</button>
        <p style="color: var(--muted); font-size: 12px; margin-top: 8px;">表头：学号 | 姓名 | 考核项名称 | 得分 | 满分</p>
      </div>
      <div class="card">
        <h3>新增目标</h3>
        <input class="input" placeholder="编码，例如 CO1" v-model="goal.code" />
        <input class="input" placeholder="目标描述" v-model="goal.name" style="margin-top: 10px;" />
        <button class="button" style="margin-top: 10px;" @click="createGoal">保存</button>
      </div>
      <div class="card">
        <h3>新增考核项</h3>
        <input class="input" placeholder="考核项名称" v-model="assessment.name" />
        <select class="input" v-model="assessment.type" style="margin-top: 10px;">
          <option value="process">过程性</option>
          <option value="final">终结性</option>
        </select>
        <input class="input" placeholder="满分" v-model="assessment.full_score" style="margin-top: 10px;" />
        <button class="button" style="margin-top: 10px;" @click="createAssessment">保存</button>
      </div>
      <div class="card">
        <h3>新增映射</h3>
        <select class="input" v-model="mapping.goal" style="margin-top: 10px;">
          <option v-for="g in goals" :key="g.id" :value="g.id">{{ g.code }} - {{ g.name }}</option>
        </select>
        <select class="input" v-model="mapping.assessment" style="margin-top: 10px;">
          <option v-for="a in assessments" :key="a.id" :value="a.id">{{ a.name }}</option>
        </select>
        <input class="input" placeholder="权重(%)" v-model="mapping.weight" style="margin-top: 10px;" />
        <button class="button" style="margin-top: 10px;" @click="createMapping">保存</button>
      </div>
    </div>

    <div class="card" style="margin-top: 20px;">
      <h3>目标列表</h3>
      <table class="table">
        <thead><tr><th>编码</th><th>描述</th></tr></thead>
        <tbody>
          <tr v-for="g in goals" :key="g.id"><td>{{ g.code }}</td><td>{{ g.name }}</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card" style="margin-top: 20px;">
      <h3>考核项</h3>
      <table class="table">
        <thead><tr><th>名称</th><th>类型</th><th>满分</th></tr></thead>
        <tbody>
          <tr v-for="a in assessments" :key="a.id"><td>{{ a.name }}</td><td>{{ a.type }}</td><td>{{ a.full_score }}</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card" style="margin-top: 20px;">
      <h3>映射关系</h3>
      <table class="table">
        <thead><tr><th>目标</th><th>考核项</th><th>权重</th></tr></thead>
        <tbody>
          <tr v-for="m in mappings" :key="m.id">
            <td>{{ goalMap[m.goal]?.code }}</td>
            <td>{{ assessmentMap[m.assessment]?.name }}</td>
            <td>{{ m.weight }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import api from "../api";

const route = useRoute();
const id = route.params.id;
const course = ref(null);
const goals = ref([]);
const assessments = ref([]);
const mappings = ref([]);
const file = ref(null);

const goal = ref({ code: "", name: "" });
const assessment = ref({ name: "", type: "process", full_score: 100 });
const mapping = ref({ goal: "", assessment: "", weight: 0 });

const load = async () => {
  const c = await api.get(`courses/${id}/`);
  course.value = c.data;
  goals.value = (await api.get(`goals/?course=${id}`)).data;
  assessments.value = (await api.get(`assessments/?course=${id}`)).data;
  mappings.value = (await api.get(`mappings/?course=${id}`)).data;
};

const createGoal = async () => {
  await api.post("goals/", { ...goal.value, course: id });
  goal.value = { code: "", name: "" };
  await load();
};

const createAssessment = async () => {
  await api.post("assessments/", { ...assessment.value, course: id });
  assessment.value = { name: "", type: "process", full_score: 100 };
  await load();
};

const createMapping = async () => {
  await api.post("mappings/", { ...mapping.value });
  mapping.value = { goal: "", assessment: "", weight: 0 };
  await load();
};

const calc = async () => {
  await api.post(`courses/${id}/calculate/`);
  alert("已计算达成度");
};

const onFile = (e) => {
  file.value = e.target.files?.[0] || null;
};

const importScores = async () => {
  if (!file.value) return alert("请先选择文件");
  const formData = new FormData();
  formData.append("file", file.value);
  await api.post(`courses/${id}/import_scores/`, formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  alert("导入成功");
};

const goalMap = computed(() => Object.fromEntries(goals.value.map(g => [g.id, g])));
const assessmentMap = computed(() => Object.fromEntries(assessments.value.map(a => [a.id, a])));

onMounted(load);
</script>
