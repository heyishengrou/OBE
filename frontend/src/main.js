import "./assets/styles.css";
import { createApp } from "vue";
import { createRouter, createWebHistory } from "vue-router";
import App from "./App.vue";
import Login from "./pages/Login.vue";
import Dashboard from "./pages/Dashboard.vue";
import Courses from "./pages/Courses.vue";
import CourseDetail from "./pages/CourseDetail.vue";
import Students from "./pages/Students.vue";
import Reports from "./pages/Reports.vue";
import Improvements from "./pages/Improvements.vue";

const routes = [
  { path: "/login", component: Login },
  { path: "/", component: Dashboard },
  { path: "/courses", component: Courses },
  { path: "/courses/:id", component: CourseDetail },
  { path: "/students", component: Students },
  { path: "/reports", component: Reports },
  { path: "/improvements", component: Improvements }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to) => {
  const token = localStorage.getItem("token");
  if (!token && to.path !== "/login") return "/login";
  if (token && to.path === "/login") return "/";
});

createApp(App).use(router).mount("#app");
