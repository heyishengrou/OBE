<template>
  <div>
    <div class="header">
      <div>
        <h2>课程配置</h2>
        <p style="color: var(--muted);">维护课程、目标与考核项</p>
      </div>
      <button class="button" @click="showForm = true">新增课程</button>
    </div>

    <div v-if="showForm" class="card" style="margin-bottom: 20px;">
      <h3>新增课程</h3>
      <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));">
        <input class="input" placeholder="课程名称" v-model="form.name" />
        <input class="input" placeholder="学期" v-model="form.semester" />
        <input class="input" placeholder="班级" v-model="form.class_name" />
      </div>
      <div style="margin-top: 12px;">
        <button class="button" @click="createCourse">保存</button>
        <button class="button secondary" @click="showForm = false">取消</button>
      </div>
    </div>

    <div class="card">
      <table class="table">
        <thead>
          <tr><th>课程</th><th>学期</th><th>班级</th><th></th></tr>
        </thead>
        <tbody>
          <tr v-for="c in courses" :key="c.id">
            <td>{{ c.name }}</td>
            <td>{{ c.semester }}</td>
            <td>{{ c.class_name }}</td>
            <td><router-link :to="`/courses/${c.id}`">配置</router-link></td>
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
const showForm = ref(false);
const form = ref({ name: "", semester: "", class_name: "" });

const load = async () => {
  const resp = await api.get("courses/");
  courses.value = resp.data;
};

const createCourse = async () => {
  await api.post("courses/", form.value);
  form.value = { name: "", semester: "", class_name: "" };
  showForm.value = false;
  await load();
};

onMounted(load);
</script>
