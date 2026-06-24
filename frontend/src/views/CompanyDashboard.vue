<script setup>
import {ref , onMounted} from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { useCompanyStore } from '@/stores/auth';
import {toast} from 'vue3-toastify'
const authStore = useAuthStore();
const companyStore = useCompanyStore();
const router = useRouter();


onMounted(async () => {
  if (!companyStore.companyDetails) {
    await companyStore.setCompanyDetails(authStore.auth_token); 
  }
  console.log("Company Details Data:", companyStore.companyDetails);
});


function logout(){
  authStore.clearUser();
  companyStore.clearCompanyDetails();
  router.push('/login');
  toast.success('Logged out')
}
</script>
<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
    <div class="app-layout">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand nav-link px-3 py-2" to="/company-dashboard" style="font-family: 'Trebuchet MS'" >Zentry</RouterLink>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
 <div class="collapse navbar-collapse" id="navbarNav">
  <div class="navbar-nav ms-auto d-flex align-items-end align-items-md-center pt-2 pt-md-0 px-3 px-md-0">
    
 <RouterLink
  v-if="companyStore.companyDetails?.company?.id"
  :to="`/company-dashboard/profile/${companyStore.companyDetails.company.id}`"
  class="btn btn-outline-light me-md-2 mb-2 mb-md-0 px-2 py-1.5"
  active-class="bg-light text-dark fw-medium"
>
  Profile
</RouterLink>

    <button class="btn btn-primary px-2 py-1.5" @click="logout">
      Logout
    </button>

  </div>
</div>
</div>
</nav>
    </div>
<div class="container-fluid min-vh-100 bg-light p-4 m-0"> 
    
<RouterView v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
</RouterView>
</div>
</div>
</template>
<style scoped>
.nav-link {
  transition: border-color 0.3s ease-in-out, background-color 0.3s ease-in-out;
  border: 1px solid transparent;
  border-radius: 5px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.navbar {
  background-color: rgb(35, 35, 35) !important;
  margin: 10px 10px 0px 10px;
  border-radius: 10px;
}

.navbar .nav-link {
  color: whitesmoke !important;
}

</style>
