<script setup>
import {onMounted, ref} from 'vue';
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify'
import { useRouter } from 'vue-router'
const authStore=useAuthStore();
const route=useRouter();
const applicationsList=ref([])


async function loadApplicationsList(){
    const response= await fetch('http://127.0.0.1:5000/admin/applications',{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
}})
    if(response.ok){
        const data= await response.json();
        applicationsList.value=data.applications;
    }
}

onMounted (async () => {
    await loadApplicationsList();
})
</script>

<template>
<div class="container mt-4 mb-5">
  <div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th scope="col" class="w-25 ps-4 py-3 text-muted">Student Name</th>
              <th scope="col" class="py-3 text-muted">Company Name</th>
              <th scope="col" class="py-3 text-muted">Drive Title</th>
              <th scope="col" class="py-3 text-muted">Job Position</th>
              <th scope="col" class="py-3 text-muted">Status</th>
            </tr>
          </thead>
          <tbody class="border-top-0">
            <tr v-for="application in applicationsList" :key="application.id">
              <td class="ps-4 fw-semibold text-dark">
                {{ application.fname }} {{ application.lname }}
              </td>
              <td class="text-muted">
                {{ application.company_name }}
              </td>
              <td class="text-muted">
                {{ application.drive_title }}
              </td>
              <td class="text-muted">
                {{ application.job_title }}
              </td>
              <td>
                <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{'bg-secondary': application.status === 'Pending', 'bg-success': application.status === 'Selected', 'bg-danger': application.status === 'Rejected', 'bg-warning': application.status === 'Shortlisted'}">
                  {{ application.status }}
                </span>
              </td>
            </tr>
            <tr v-if="!applicationsList || applicationsList.length === 0">
               <td colspan="5" class="text-center text-muted py-5">
                   <i class="bi bi-file-earmark-text fs-4 d-block mb-2"></i>
                   No applications found.
               </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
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