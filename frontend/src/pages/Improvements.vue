<template>
  <div>
    <div class="header">
      <div>
        <h2>改进方案</h2>
        <p style="color: var(--muted);">记录教学闭环改进动作</p>
      </div>
      <button class="button" @click="showForm = true">新增方案</button>
    </div>

    <div v-if="showForm" class="card" style="margin-bottom: 20px;">
      <select class="input" v-model="form.goal" style="margin-bottom: 10px;">
        <option v-for="g in goals" :key="g.id" :value="g.id">{{ g.code }} - {{ g.name }}</option>
      </select>
      <input class="input" placeholder="学期" v-model="form.term" style="margin-bottom: 10px;" />
      <textarea class="input" rows="4" placeholder="改进内容" v-model="form.content"></textarea>
      <div style="margin-top: 10px;">
        <button class="button" @click="create">保存</button>
        <button class="button secondary" @click="showForm = false">取消</button>
      </div>
    </div>

    <div class="card">
      <table class="table">
        <thead><tr><th>目标</th><th>学期</th><th>内容</th></tr></thead>
        <tbody>
          <tr v-for="p in plans" :key="p.id">
            <td>{{ goalMap[p.goal]?.code }} - {{ goalMap[p.goal]?.name }}</td>
            <td>{{ p.term }}</td>
            <td>{{ p.content }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import api from "../api";

const plans = ref([]);
const goals = ref([]);
const showForm = ref(false);
const form = ref({ goal: "", term: "", content: "" });

const load = async () => {
  goals.value = await api.get("goals/").then(r => r.data);
  plans.value = await api.get("improvements/").then(r => r.data);
};

const create = async () => {
  await api.post("improvements/", form.value);
  form.value = { goal: "", term: "", content: "" };
  showForm.value = false;
  await load();
};

const goalMap = computed(() => Object.fromEntries(goals.value.map(g => [g.id, g])));

onMounted(load);
</script>
