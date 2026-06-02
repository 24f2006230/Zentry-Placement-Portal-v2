<script setup>
import {onMounted, ref} from 'vue';
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify'
import { useRouter } from 'vue-router'
const authStore=useAuthStore();
const DrivesList=ref([])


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

onMounted (async () => {
    await loadDrivesList();
})
</script>

<template>
<div class="container-fluid bg-light p-4 m-0">
    <div v-if="$route.path !== '/admin-dashboard/view/drives'" class="container-fluid bg-light px-4 pt-3">
  <button  @click="$router.push('/admin-dashboard/view/drives')" class="btn btn-outline-dark mb-3">
    &larr; Back to Drives List
  </button>
  </div>
    <div v-if="$route.path === '/admin-dashboard/view/drives'" class="container">
    <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
                <tr>
                    <th scope="col">Title</th>
                    <th scope="col">Company Name</th>
                    <th scope="col">Status</th>
                    <th scope="col">Position</th>
                    <th scope="col">Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="drive in DrivesList">
                    <td>{{ drive.title }}</td>
                    <td>{{ drive.company_name }}</td>
                    <td><span  class="badge text-capitalize":class="{'bg-success': drive.status_of_drive === 'active','bg-primary': drive.status_of_drive === 'upcoming','bg-secondary': drive.status_of_drive === 'closed'}">
                        {{ drive.status_of_drive }}</span></td>
                    <td>{{ drive.job_title }}</td>
                    <td><RouterLink :to="`/admin-dashboard/view/drives/${drive.id}`" class="btn btn-primary">Info</RouterLink></td>
                </tr>
                </tbody>
    </table>
    </div>
    <div v-if="DrivesList.length === 0" class="text-center p-5">
        <p class="text-muted">No drives found.</p>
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