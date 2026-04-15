<script setup>
import { computed, onMounted, ref } from "vue";

const db = ref("postgres");
const tasks = ref([]);
const loading = ref(false);
const error = ref("");
const healthError = ref("");
const dbHealth = ref({
  postgres: { ok: null, error: "" },
  maria: { ok: null, error: "" },
  mongo: { ok: null, error: "" }
});
const showModal = ref(false);
const editingId = ref(null);
const form = ref({
  title: "",
  description: "",
  status: "pending"
});

const modalTitle = computed(() => (editingId.value ? "Edit Task" : "Create Task"));

async function parseResponsePayload(response) {
  const contentType = response.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    return null;
  }
  try {
    return await response.json();
  } catch {
    return null;
  }
}

async function requestApi(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error("Cannot connect to backend API. Please ensure Flask is running on 127.0.0.1:5000.");
  }

  const payload = await parseResponsePayload(response);
  if (!response.ok) {
    throw new Error(payload?.message || `Request failed (${response.status})`);
  }
  return payload;
}

async function fetchDatabaseHealth() {
  healthError.value = "";
  try {
    const response = await fetch("/api/health/databases");
    const payload = await parseResponsePayload(response);
    const data = payload?.data;
    if (!data) {
      throw new Error("Health check response is invalid");
    }
    dbHealth.value = {
      postgres: {
        ok: Boolean(data.postgres?.ok),
        error: data.postgres?.error || ""
      },
      maria: {
        ok: Boolean(data.maria?.ok),
        error: data.maria?.error || ""
      },
      mongo: {
        ok: Boolean(data.mongo?.ok),
        error: data.mongo?.error || ""
      }
    };
  } catch {
    healthError.value = "Cannot fetch database health. Please ensure backend is running.";
    dbHealth.value = {
      postgres: { ok: false, error: "backend unavailable" },
      maria: { ok: false, error: "backend unavailable" },
      mongo: { ok: false, error: "backend unavailable" }
    };
  }
}

async function fetchTasks() {
  loading.value = true;
  error.value = "";
  try {
    const payload = await requestApi(`/api/tasks?db=${db.value}`);
    tasks.value = payload.data || [];
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editingId.value = null;
  form.value = { title: "", description: "", status: "pending" };
  showModal.value = true;
}

function openEdit(task) {
  editingId.value = task.id;
  form.value = {
    title: task.title,
    description: task.description || "",
    status: task.status || "pending"
  };
  showModal.value = true;
}

async function submitTask() {
  error.value = "";
  const method = editingId.value ? "PUT" : "POST";
  const endpoint = editingId.value
    ? `/api/tasks/${editingId.value}?db=${db.value}`
    : `/api/tasks?db=${db.value}`;

  try {
    await requestApi(endpoint, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form.value)
    });
    showModal.value = false;
    await fetchTasks();
  } catch (err) {
    error.value = err.message;
  }
}

async function removeTask(taskId) {
  const confirmed = window.confirm("Delete this task?");
  if (!confirmed) return;
  error.value = "";
  try {
    await requestApi(`/api/tasks/${taskId}?db=${db.value}`, {
      method: "DELETE"
    });
    await fetchTasks();
  } catch (err) {
    error.value = err.message;
  }
}

async function toggleStatus(task) {
  const nextStatus = task.status === "done" ? "pending" : "done";
  error.value = "";
  try {
    await requestApi(`/api/tasks/${task.id}?db=${db.value}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: task.title,
        description: task.description || "",
        status: nextStatus
      })
    });
    await fetchTasks();
  } catch (err) {
    error.value = err.message;
  }
}

onMounted(fetchTasks);
onMounted(fetchDatabaseHealth);
</script>

<template>
  <main class="min-h-screen p-4 md:p-8">
    <div class="mx-auto max-w-5xl">
      <header class="mb-6 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 class="text-2xl font-bold text-slate-800">TriDB Task Engine</h1>
          <p class="text-sm text-slate-600">Unified API across MariaDB, PostgreSQL and MongoDB</p>
        </div>
        <div class="flex items-center gap-2">
          <label class="text-sm font-medium text-slate-700">Database</label>
          <select v-model="db" class="rounded border px-3 py-2" @change="fetchTasks">
            <option value="maria">MariaDB</option>
            <option value="postgres">PostgreSQL</option>
            <option value="mongo">MongoDB</option>
          </select>
          <button class="rounded bg-slate-800 px-3 py-2 text-white" @click="openCreate">
            New Task
          </button>
        </div>
      </header>

      <section class="mb-5 rounded-lg border bg-white p-4 shadow-sm">
        <div class="mb-3 flex items-center justify-between">
          <h2 class="font-semibold text-slate-800">Database Connections</h2>
          <button class="rounded border px-3 py-1 text-sm" @click="fetchDatabaseHealth">
            Refresh
          </button>
        </div>
        <p v-if="healthError" class="mb-2 text-sm text-red-600">{{ healthError }}</p>
        <div class="grid grid-cols-1 gap-2 md:grid-cols-3">
          <div class="rounded border p-3">
            <p class="text-sm font-medium text-slate-700">PostgreSQL</p>
            <p :class="dbHealth.postgres.ok ? 'text-green-600' : 'text-red-600'">
              {{ dbHealth.postgres.ok ? "Connected" : "Disconnected" }}
            </p>
            <p v-if="dbHealth.postgres.error" class="mt-1 text-xs text-slate-500">
              {{ dbHealth.postgres.error }}
            </p>
          </div>
          <div class="rounded border p-3">
            <p class="text-sm font-medium text-slate-700">MariaDB</p>
            <p :class="dbHealth.maria.ok ? 'text-green-600' : 'text-red-600'">
              {{ dbHealth.maria.ok ? "Connected" : "Disconnected" }}
            </p>
            <p v-if="dbHealth.maria.error" class="mt-1 text-xs text-slate-500">
              {{ dbHealth.maria.error }}
            </p>
          </div>
          <div class="rounded border p-3">
            <p class="text-sm font-medium text-slate-700">MongoDB</p>
            <p :class="dbHealth.mongo.ok ? 'text-green-600' : 'text-red-600'">
              {{ dbHealth.mongo.ok ? "Connected" : "Disconnected" }}
            </p>
            <p v-if="dbHealth.mongo.error" class="mt-1 text-xs text-slate-500">
              {{ dbHealth.mongo.error }}
            </p>
          </div>
        </div>
      </section>

      <p v-if="error" class="mb-4 rounded border border-red-200 bg-red-50 px-4 py-3 text-red-700">
        {{ error }}
      </p>

      <p v-if="loading" class="text-slate-600">Loading...</p>

      <section v-else class="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="task in tasks"
          :key="task.id"
          class="rounded-lg border bg-white p-4 shadow-sm"
        >
          <div class="mb-2 flex items-center justify-between">
            <h2 class="font-semibold text-slate-800">{{ task.title }}</h2>
            <span
              class="rounded px-2 py-1 text-xs"
              :class="
                task.status === 'done'
                  ? 'bg-green-100 text-green-700'
                  : 'bg-amber-100 text-amber-700'
              "
            >
              {{ task.status }}
            </span>
          </div>

          <p class="mb-3 text-sm text-slate-600">{{ task.description || "No description" }}</p>

          <div class="flex items-center justify-between">
            <label class="flex cursor-pointer items-center gap-2 text-sm text-slate-700">
              <input type="checkbox" :checked="task.status === 'done'" @change="toggleStatus(task)" />
              Done
            </label>
            <div class="flex gap-2">
              <button class="rounded border px-2 py-1 text-sm" @click="openEdit(task)">Edit</button>
              <button class="rounded border border-red-200 px-2 py-1 text-sm text-red-600" @click="removeTask(task.id)">
                Delete
              </button>
            </div>
          </div>
        </article>
      </section>
    </div>

    <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4">
      <div class="w-full max-w-md rounded-lg bg-white p-5 shadow-lg">
        <h3 class="mb-4 text-lg font-semibold">{{ modalTitle }}</h3>
        <div class="mb-3">
          <label class="mb-1 block text-sm text-slate-700">Title</label>
          <input v-model="form.title" class="w-full rounded border px-3 py-2" />
        </div>
        <div class="mb-3">
          <label class="mb-1 block text-sm text-slate-700">Description</label>
          <textarea v-model="form.description" class="w-full rounded border px-3 py-2" rows="3"></textarea>
        </div>
        <div class="mb-5">
          <label class="mb-1 block text-sm text-slate-700">Status</label>
          <select v-model="form.status" class="w-full rounded border px-3 py-2">
            <option value="pending">pending</option>
            <option value="done">done</option>
          </select>
        </div>
        <div class="flex justify-end gap-2">
          <button class="rounded border px-3 py-2" @click="showModal = false">Cancel</button>
          <button class="rounded bg-slate-800 px-3 py-2 text-white" @click="submitTask">Save</button>
        </div>
      </div>
    </div>
  </main>
</template>
