<script setup>
import LoadingOverlay from '@/components/LoadingOverlay.vue'
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/store'
import { useCompanyStore } from '@/stores/store'

const authStore = useAuthStore()
const companyStore = useCompanyStore()


</script>

<template>
  <div>
     <LoadingOverlay />
  <div v-if="$route.meta.isPublic" class="app-layout">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand nav-link px-3 py-1" :class="{ 'border border-secondary rounded fw-bold': $route.path === '/' }"to="/" style="font-family: 'Trebuchet MS'" >Zentry</RouterLink>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto mb-2 mb-lg-0">
            <li class="nav-item">
  <RouterLink 
    class="nav-link px-3 py-2" 
    :class="{ 'border border-secondary rounded fw-bold': $route.path === '/register' }" 
    to="/register"
  >
    Register
  </RouterLink>
</li>

<li class="nav-item">
  <RouterLink 
    class="nav-link px-3 py-2" 
    :class="{ 'border border-secondary rounded fw-bold': $route.path === '/login' }" 
    to="/login"
  >
    Login
  </RouterLink>
</li>
</ul>
        </div>
      </div>
    </nav>
    </div>
    <div class="w-100 min-vh-100 m-0 p-0">
    <RouterView v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
  </RouterView>
</div>
    </div>
</template>

<style scoped>
html, body, #app {
  margin: 0;
  padding: 0;
  width: 100%;
  min-height: 100vh;
}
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
.navbar{
  background-color: rgb(35, 35, 35) !important;
  margin: 10px 10px 0px 10px;
  border-radius:10px;
}
.nav-link {
  color: whitesmoke;
}
</style>