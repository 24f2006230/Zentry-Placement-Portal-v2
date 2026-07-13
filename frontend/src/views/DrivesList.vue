<script setup>
import {onMounted,computed, ref} from 'vue';
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify'
import { useRouter } from 'vue-router'
const authStore=useAuthStore();
const DrivesList=ref([])
const router=useRouter();
const selectedPosition = ref('');

async function loadDrivesList(){
    const response= await fetch('http://127.0.0.1:5000/admin/drives',{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
}})
    if(response.ok){
        const data= await response.json();
        DrivesList.value=data.drives;
    }
}
const filteredDrivesList = computed(() => {
  if (!selectedPosition.value) {
    return DrivesList.value;
  }
  return DrivesList.value.filter(drive => drive.job_title === selectedPosition.value);
});

onMounted (async () => {
    await loadDrivesList();
    try {
    await authStore.fetchPositions();
  } catch (e) {
    console.error("Failed to fetch positions for dropdown", e);
  }
})
</script>

<template>
<div class="container-fluid bg-light p-4 m-0">
    <div v-if="$route.path !== '/admin-dashboard/view/drives'" class="container-fluid bg-light px-4 pt-3">
  <button  @click="$router.push('/admin-dashboard/view/drives')" class="btn btn-outline-dark mb-3">
    &larr; Back to Drives List
  </button>
  </div>
   <div v-if="$route.path === '/admin-dashboard/view/drives'" class="container mt-4 mb-5">
    <div class="d-flex justify-content">
    <h2>All Drives</h2><div class="mb-3 w-25 ms-auto">
  <label for="positionFilter" class="form-label fw-bold">Select Position:</label>
  <select id="positionFilter" class="form-select" v-model="selectedPosition">
    <option value="">All Positions</option>
    <option v-for="pos in authStore.positions" :key="pos.job_title" :value="pos.job_title">
  {{ pos.job_title }}
</option>
  </select>
</div>
</div>
  <div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th scope="col" class="w-25 ps-4 py-3 text-muted">Title</th>
              <th scope="col" class="py-3 text-muted">Company Name</th>
              <th scope="col" class="py-3 text-muted">Status</th>
              <th scope="col" class="py-3 text-muted">Position</th>
              <th scope="col" style="text-align: center;" class="py-3 text-muted">No. of Applications</th>
              <th scope="col" class="pe-4 py-3 text-end text-muted">Actions</th>
            </tr>
          </thead>
          <tbody class="border-top-0">
            <tr v-for="drive in filteredDrivesList" :key="drive.id">
              <td class="ps-4 fw-semibold text-dark">
                {{ drive.title }}
              </td>
              <td class="text-muted">
                {{ drive.company_name }}
              </td>
              <td>
                <span class="badge rounded-pill px-3 py-2 text-capitalize" 
                      :class="{'bg-success': drive.status_of_drive === 'active', 'bg-primary': drive.status_of_drive === 'upcoming', 'bg-secondary': drive.status_of_drive === 'closed'}">
                  {{ drive.status_of_drive }}
                </span>
              </td>
              <td class="text-muted">
                {{ drive.job_title }}
              </td>
              <td class="text-muted" style="text-align: center;">
                {{ drive.applications }}
              </td>
              <td class="pe-4">
                <div class="d-flex justify-content-end gap-2 m-0">
                  <RouterLink :to="`/admin-dashboard/view/drives/${drive.id}`" class="btn btn-primary px-3">
                    Info
                  </RouterLink>
                </div>
              </td>
            </tr>
            <tr v-if="!filteredDrivesList || filteredDrivesList.length === 0">
              <td colspan="5" class="text-center text-muted py-5">
                <i class="bi bi-briefcase fs-4 d-block mb-2"></i>
                No drives found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</div>
 <RouterView v-slot="{ Component,route }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
      </RouterView>
</div>
</template>
    <style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}</style>