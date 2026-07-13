<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore , useCompanyStore } from '@/stores/store';
import {toast} from 'vue3-toastify';

const authStore = useAuthStore();
const router = useRouter();
const companyStore=useCompanyStore();

const company=companyStore.companyDetails
function logout(){
  authStore.clearUser();
  router.push('/login');
}
async function deleteAccount() {
  if (!confirm("Are you sure you want to delete this company account? This action cannot be undone.")) {
    return;
  }
  authStore.startLoading();
  try {
    const response = await fetch('http://127.0.0.1:5000/company/profile', {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });
    if (response.ok) {
    toast.success("Company account deleted successfully");
    companyStore.clearCompanyDetails();
    authStore.clearUser();
    router.push('/');
    }else {
      toast.error("Failed to delete company account");
    }
  } catch (error) {
    console.error("Error deleting company account:", error);
    toast.error("An error occurred while deleting the company account");
  }
  authStore.stopLoading();
}
</script>
<template>
    <div class="container-fluid min-vh-100 bg-light p-4 m-0">
        <h1>Company Account Rejected</h1>
        <p>We regret to inform you that your company account has been rejected. Please contact support for more information or to reapply.</p>
        <hr>
        <div class="d-flex justify-content-end mb-3">
            <button class="btn btn-outline-secondary m-1" @click="logout">Logout</button>
            <button class="btn btn-outline-secondary m-1" @click="deleteAccount">Delete Account</button>
        </div>
    </div>
</template>