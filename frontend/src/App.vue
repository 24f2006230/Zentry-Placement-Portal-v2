<script setup>
import LoadingOverlay from '@/components/LoadingOverlay.vue'
import { useAuthStore } from '@/stores/store'
import { useCompanyStore } from '@/stores/store'

const authStore = useAuthStore()
const companyStore = useCompanyStore()


</script>

<template>
  <div>
     <LoadingOverlay />
  <div v-if="$route.meta.isPublic" class="app-layout">
    <nav class="navbar navbar-expand-lg custom-navbar" data-bs-theme="dark">
        <div class="container-fluid px-4">
          <RouterLink class="navbar-brand d-flex align-items-center" to="/">
            <span class="zentry-brand">Zentry</span>
          </RouterLink>
        
        <button class="navbar-toggler border-0 shadow-none" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
            <span class="navbar-toggler-icon"></span>
          </button>

          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto mb-2 mb-lg-0 gap-3 align-items-center pt-3 pt-lg-0">
              <li class="nav-item">
                <RouterLink
                  class="nav-link register-btn px-4 py-2 rounded-pill fw-bold transition-all"
                  to="/register"
                >
                  Register
                </RouterLink>
              </li>
              <li class="nav-item">
                <RouterLink
                  class="nav-link custom-link px-4 py-2 rounded-pill transition-all"
                  :class="{ 'active-link': $route.path === '/login' }"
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
.custom-link {
  color: #a1a1aa !important;
  font-weight: 500;
  border: 1px solid transparent;
}

.custom-link:hover {
  color: #ffffff !important;
  background-color: rgba(255, 255, 255, 0.1);
}

.active-link {
  color: #ffffff !important;
  background-color: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
}
.register-btn {
  background-color: #ffffff;
  color: #121212 !important;
  border: 1px solid #ffffff;
}

.register-btn:hover {
  background-color: #e4e4e7;
  color: #000000 !important;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 255, 255, 0.2);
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