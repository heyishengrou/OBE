<template>
  <div>
    <div class="header">
      <div>
        <h2>{{ course?.name }}</h2>
        <p style="color: var(--muted);">课程目标与考核配置</p>
      </div>
      <div>
        <button class="button callout" @click="calc">计算达成度</button>
        <button class="button secondary" style="margin-left: 8px;" @click="downloadCsv">导出映射CSV</button>
      </div>
    </div>

    <div v-if="unmapped.length" class="card" style="border-left: 4px solid var(--warning);">
      <h4>未关联目标</h4>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <span class="badge" v-for="g in unmapped" :key="g.id">{{ g.code }} {{ g.name }}</span>
      </div>
    </div>

    <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); margin-top: 20px;">
      <div class="card">
        <h3>成绩导入</h3>
        <input type="file" class="input" @change="onFile" />
        <button class="button callout" style="margin-top: 10px;" @click="importScores">导入</button>
        <p style="color: var(--muted); font-size: 12px; margin-top: 8px;">表头：学号 | 姓名 | 考核项名称 | 得分 | 满分</p>
      </div>
      <div class="card">
        <h3>新增目标</h3>
        <input class="input" placeholder="编码，例如 CO1" v-model="goal.code" />
        <input class="input" placeholder="目标描述" v-model="goal.name" style="margin-top: 10px;" />
        <select class="input" v-model="goal.goal_type" style="margin-top:10px;">
          <option value="core">核心目标</option>
          <option value="support">支撑目标</option>
        </select>
        <select class="input" v-model="goal.parent" style="margin-top:10px;">
          <option :value="null">无父目标</option>
          <option v-for="g in goals" :key="g.id" :value="g.id">{{ g.code }} - {{ g.name }}</option>
        </select>
        <button class="button callout" style="margin-top: 10px;" @click="createGoal">保存</button>
      </div>
      <div class="card">
        <h3>新增教学内容</h3>
        <input class="input" placeholder="教学内容标题" v-model="content.title" />
        <textarea class="input" rows="3" placeholder="描述" v-model="content.description" style="margin-top:10px;"></textarea>
        <button class="button callout" style="margin-top: 10px;" @click="createContent">保存</button>
      </div>
      <div class="card">
        <h3>新增考核项</h3>
        <input class="input" placeholder="考核项名称" v-model="assessment.name" />
        <select class="input" v-model="assessment.type" style="margin-top: 10px;">
          <option value="process">过程性</option>
          <option value="final">终结性</option>
        </select>
        <input class="input" placeholder="满分" v-model="assessment.full_score" style="margin-top: 10px;" />
        <button class="button callout" style="margin-top: 10px;" @click="createAssessment">保存</button>
      </div>
    </div>

    <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); margin-top: 20px;">
      <div class="card">
        <h3>课程目标（拖拽到右侧）</h3>
        <div v-for="g in goals" :key="g.id" class="card" draggable="true" @dragstart="onDragGoal(g)">
          <strong>{{ g.code }}</strong> {{ g.name }}
          <span class="badge" style="margin-left: 8px;">{{ g.goal_type === 'core' ? '核心' : '支撑' }}</span>
        </div>
      </div>
      <div class="card">
        <h3>教学内容（放入目标）</h3>
        <div
          v-for="c in contents"
          :key="c.id"
          class="card"
          style="cursor:grab;"
          @dragover.prevent
          @drop="bindGoalToContentDirect(c.id)"
        >
          <strong>{{ c.title }}</strong>
          <p style="color: var(--muted);">{{ c.description }}</p>
        </div>
        <p style="color: var(--muted); font-size: 12px;">提示：拖拽目标到具体内容块完成关联</p>
      </div>
      <div class="card">
        <h3>考核方式（放入目标）</h3>
        <div
          v-for="a in assessments"
          :key="a.id"
          class="card"
          style="cursor:grab;"
          @dragover.prevent
          @drop="bindGoalToAssessmentDirect(a.id)"
        >
          <strong>{{ a.name }}</strong>
          <p style="color: var(--muted);">{{ a.type }}</p>
        </div>
        <p style="color: var(--muted); font-size: 12px;">提示：拖拽目标到具体考核项，会提示输入权重</p>
      </div>
    </div>

    <div class="card" style="margin-top: 20px;">
      <h3>目标-内容映射</h3>
      <table class="table">
        <thead><tr><th>目标</th><th>内容</th></tr></thead>
        <tbody>
          <tr v-for="m in contentMappings" :key="m.id">
            <td>{{ goalMap[m.goal]?.code }}</td>
            <td>{{ contentMap[m.content]?.title }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="card" style="margin-top: 20px;">
      <h3>目标-考核映射</h3>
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
const contents = ref([]);
const assessments = ref([]);
const mappings = ref([]);
const contentMappings = ref([]);
const unmapped = ref([]);

const goal = ref({ code: "", name: "", goal_type: "core", parent: null });
const content = ref({ title: "", description: "" });
const assessment = ref({ name: "", type: "process", full_score: 100 });

const file = ref(null);
const dragGoal = ref(null);

const load = async () => {
  course.value = (await api.get(`courses/${id}/`)).data;
  goals.value = (await api.get(`goals/?course=${id}`)).data;
  contents.value = (await api.get(`contents/?course=${id}`)).data;
  assessments.value = (await api.get(`assessments/?course=${id}`)).data;
  mappings.value = (await api.get(`mappings/?course=${id}`)).data;
  contentMappings.value = (await api.get(`content-mappings/?course=${id}`)).data;
  const check = await api.get(`courses/${id}/mapping_check/`);
  unmapped.value = check.data.unmapped_goals || [];
};

const createGoal = async () => {
  await api.post("goals/", { ...goal.value, course: id, parent: goal.value.parent || null });
  goal.value = { code: "", name: "", goal_type: "core", parent: null };
  await load();
};

const createContent = async () => {
  await api.post("contents/", { ...content.value, course: id });
  content.value = { title: "", description: "" };
  await load();
};

const createAssessment = async () => {
  await api.post("assessments/", { ...assessment.value, course: id });
  assessment.value = { name: "", type: "process", full_score: 100 };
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

const onDragGoal = (g) => {
  dragGoal.value = g;
};

const bindGoalToContentDirect = async (contentId) => {
  if (!dragGoal.value) return alert("请先拖拽一个目标");
  await api.post("content-mappings/", { goal: dragGoal.value.id, content: contentId });
  await load();
};

const bindGoalToAssessmentDirect = async (assessmentId) => {
  if (!dragGoal.value) return alert("请先拖拽一个目标");
  const weight = prompt("请输入该目标在此考核项的权重(%)", "20");
  if (weight === null) return;
  await api.post("mappings/", {
    goal: dragGoal.value.id,
    assessment: assessmentId,
    weight: Number(weight) || 0
  });
  await load();
};

const downloadCsv = async () => {
  const resp = await api.get(`courses/${id}/mapping_export/`);
  const blob = new Blob([resp.data.csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `course_${id}_mapping.csv`;
  a.click();
  URL.revokeObjectURL(url);
};

const goalMap = computed(() => Object.fromEntries(goals.value.map(g => [g.id, g])));
const assessmentMap = computed(() => Object.fromEntries(assessments.value.map(a => [a.id, a])));
const contentMap = computed(() => Object.fromEntries(contents.value.map(c => [c.id, c])));

onMounted(load);
</script>
