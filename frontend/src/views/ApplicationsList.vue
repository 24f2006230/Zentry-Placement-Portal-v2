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
<div class="container">
<div class="container-fluid bg-light p-4 m-0">
    <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
                <tr>
                    <th scope="col">Student Name</th>
                    <th scope="col">Company Name</th>
                    <th scope="col">Drive Title</th>
                    <th scope="col">Job Position</th>
                    <th scope="col">Status</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="application in applicationsList">
                    <td>{{ application.fname }} {{ application.lname }}</td>
                    <td>{{ application.company_name }}</td>
                    <td>{{ application.drive_title }}</td>
                    <td>{{ application.job_title }}</td>
                    <td><span :class="{'bg-warning': application.status === 'pending','bg-success': application.status === 'accepted','bg-danger':application.status==='rejected'}"">{{ application.status }}</span></td>
                </tr>
                </tbody>
    </table>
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