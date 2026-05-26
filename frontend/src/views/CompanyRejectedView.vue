<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
const authStore = useAuthStore();
const router = useRouter();

function logout(){
  authStore.clearUser();
  router.push('/login');
}
</script>
<template>
    <div class="container-fluid min-vh-100 bg-light p-4 m-0">
        <h1>Company Account Rejected</h1>
        <p>We regret to inform you that your company account has been rejected. Please contact support for more information or to reapply.</p>
        <hr>
        <div class="d-flex justify-content-end mb-3">
            <button class="btn btn-outline-secondary" @click="logout">Logout</button>
        </div>
    </div>
</template>