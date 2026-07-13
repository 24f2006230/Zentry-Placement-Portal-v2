<script setup>
import { useCompanyStore } from '@/stores/store';
import { useRouter,useRoute } from 'vue-router';
const companyStore=useCompanyStore();
const router=useRouter();
const route=useRoute();

</script>
<template>
       <div class="w-100 m-0">
        <div class="d-flex justify-content">
        <h2 class=" text-start fw-light mb-3">
  Welcome, <span class="fw-bold text-seconda" style="font-family: 'Trebuchet MS">{{ companyStore.companyDetails?.company?.name }}</span></h2>
  <button v-if="$route.path !== '/company-dashboard/closed'"
        type="button"
        @click="router.push('/company-dashboard/closed')"
        class="btn ms-auto rounded-pill btn-dark"
      >
        Closed Drives
      </button>
      </div>
        
    <ul class="nav nav-tabs justify-content-md-center flex-nowrap overflow-x-auto pb-1">
  <li class="nav-item">
  <RouterLink class="nav-link" active-class="active" to="/company-dashboard/active">Active Drives</RouterLink>
</li>
<li class="nav-item">
  <RouterLink class="nav-link" active-class="active" to="/company-dashboard/upcoming">Upcoming Drives</RouterLink>
</li>
  <li class="nav-item">
    <RouterLink class="nav-link" active-class="active" to="/company-dashboard/create-drive">Create Drive</RouterLink>
  </li>
  <li v-if="route.name==='drive-edit'" class="nav-item">
    <RouterLink class="nav-link" active-class="active" :to="{ name: 'drive-edit', params: { id: route.params.id } }">Edit Drive</RouterLink>
  </li>
  <li v-if="route.name==='drive-info'" class="nav-item">
    <RouterLink class="nav-link" active-class="active":to="{ name: 'drive-info', params: { id: route.params.id } }">Drive Info</RouterLink>
  </li>
  <li v-if="route.name==='drive-applications'" class="nav-item">
    <RouterLink class="nav-link" active-class="active":to="{ name: 'drive-applications', params: { id: route.params.id } }">Applications</RouterLink>
  </li>
  <li v-if="$route.path==='/company-dashboard/closed'" class="nav-item">
    <RouterLink class="nav-link" active-class="active":to="{ name: 'drives-closed', params: { id: route.params.id } }">Closed Drives</RouterLink>
  </li>
</ul>
<div>
  <RouterView v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
</RouterView></div>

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
}
    .nav-tabs .nav-link {
  color: #495057;
  background: transparent;
  border: 1px solid transparent;
  font-family: 'Trebuchet MS';
}

.nav-tabs .nav-link:hover {
  color: #0d6efd;
  background-color: #f8f9fa;
  border-color: #dee2e6 #dee2e6 transparent;
}

.nav-tabs .nav-link.router-link-active,
.nav-tabs .nav-link.active {
  color: #212529 !important;
  background-color: #ffffff !important;
  border-color: #dee2e6 #dee2e6 #fff !important;
  font-weight: 600;
}
</style>