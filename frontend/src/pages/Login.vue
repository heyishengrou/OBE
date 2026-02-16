<template>
  <div class="main" style="max-width: 420px; margin: 10vh auto;">
    <div class="card glow">
      <h2>欢迎回来</h2>
      <p style="color: var(--muted);">登录以进入课程达成度系统</p>
      <form @submit.prevent="submit">
        <div style="margin-top: 16px;">
          <label>用户名</label>
          <input class="input" v-model="username" />
        </div>
        <div style="margin-top: 16px;">
          <label>密码</label>
          <input class="input" type="password" v-model="password" />
        </div>
        <button class="button" style="width: 100%; margin-top: 20px;">登录</button>
        <p v-if="error" style="color: var(--danger); margin-top: 10px;">{{ error }}</p>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import api from "../api";
import { useRouter } from "vue-router";

const username = ref("");
const password = ref("");
const error = ref("");
const router = useRouter();

const submit = async () => {
  error.value = "";
  try {
    const resp = await api.post("auth/login/", { username: username.value, password: password.value });
    localStorage.setItem("token", resp.data.token);
    router.push("/");
  } catch (e) {
    error.value = "登录失败，请检查账号密码";
  }
};
</script>
