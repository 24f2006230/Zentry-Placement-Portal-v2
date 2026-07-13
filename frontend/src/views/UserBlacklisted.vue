<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/store';
const authStore = useAuthStore();
const router = useRouter();

function logout(){
  authStore.clearUser();
  router.push('/login');
}

</script>
<template>
    <div class="container-fluid min-vh-100 bg-light p-4 m-0">
        <h1>Your Account has been Blacklisted</h1>
        <p>We regret to inform you that your Zentry account is Blacklisted. Contact Admin and Try logging again</p>
        <hr>
        <div class="d-flex justify-content-end mb-3">
            <button class="btn btn-outline-secondary" @click="logout">Logout</button>
        </div>
        
    </div>
</template>