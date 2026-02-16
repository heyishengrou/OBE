<template>
  <div v-if="route.path === '/login'">
    <router-view />
  </div>
  <div v-else class="app-shell">
    <aside class="sidebar">
      <div class="brand">OBE Insight</div>
      <div class="nav">
        <router-link to="/" exact-active-class="active">概览</router-link>
        <router-link to="/courses" exact-active-class="active">课程配置</router-link>
        <router-link to="/students" exact-active-class="active">学生</router-link>
        <router-link to="/reports" exact-active-class="active">报表</router-link>
        <router-link to="/improvements" exact-active-class="active">改进方案</router-link>
      </div>
      <button class="button ghost" style="margin-top: 30px" @click="logout">退出登录</button>
    </aside>
    <main class="main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const logout = () => {
  localStorage.removeItem("token");
  router.push("/login");
};
</script>
