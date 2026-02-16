<template>
  <div>
    <div class="header">
      <div>
        <h2>学生管理</h2>
        <p style="color: var(--muted);">维护学生基本信息</p>
      </div>
      <button class="button" @click="showForm = true">新增学生</button>
    </div>

    <div v-if="showForm" class="card" style="margin-bottom: 20px;">
      <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));">
        <input class="input" placeholder="学号" v-model="form.student_no" />
        <input class="input" placeholder="姓名" v-model="form.name" />
        <input class="input" placeholder="班级" v-model="form.class_name" />
      </div>
      <div style="margin-top: 12px;">
        <button class="button" @click="createStudent">保存</button>
        <button class="button secondary" @click="showForm = false">取消</button>
      </div>
    </div>

    <div class="card">
      <table class="table">
        <thead><tr><th>学号</th><th>姓名</th><th>班级</th></tr></thead>
        <tbody>
          <tr v-for="s in students" :key="s.id">
            <td>{{ s.student_no }}</td>
            <td>{{ s.name }}</td>
            <td>{{ s.class_name }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api";

const students = ref([]);
const showForm = ref(false);
const form = ref({ student_no: "", name: "", class_name: "" });

const load = async () => {
  const resp = await api.get("students/");
  students.value = resp.data;
};

const createStudent = async () => {
  await api.post("students/", form.value);
  showForm.value = false;
  form.value = { student_no: "", name: "", class_name: "" };
  await load();
};

onMounted(load);
</script>
