<script setup>
import {ref , onMounted} from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore ,useStudentStore } from '@/stores/auth';
import { toast } from 'vue3-toastify';
const authStore = useAuthStore();
const studentStore = useStudentStore();
const router = useRouter();
const searchQuery = ref('');
const backurls=['/student-dashboard/search','/student-dashboard/view/drives','/student-dashboard/view/companies','/student-dashboard/applications'];
const backurlname=['student-drive-info']
async function handleSearch() {
  if (searchQuery.value.trim() === '') {
    toast.error('Please enter a search query.');
    return;
  }
  router.push({ name: 'student-search', query: { q: searchQuery.value } });
}

onMounted(async () => {
  if (!studentStore.studentDetails) {
    await studentStore.setStudentDetails(authStore.auth_token);
  }
  console.log("Student Details Data:", studentStore.studentDetails);
});

function logout(){
  authStore.clearUser();
  studentStore.clearStudentDetails();
  router.push('/login');
  toast.success('Logged out')
}

</script>

<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
    <div class="app-layout">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand nav-link px-3 py-2" to="/student-dashboard" style="font-family: 'Trebuchet MS'" >Zentry</RouterLink>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
 <div class="collapse navbar-collapse" id="navbarNav">
    <div class="container-fluid light  d-flex align-items-center px-3 py-1">
    <form class="d-flex" role="search">
      <input class="form-control me-2" v-model="searchQuery" type="search" placeholder="Search"/>
      <button class="btn btn-secondary" @click.prevent="handleSearch">Search</button>
    </form>
    </div>
  <div class="navbar-nav ms-auto d-flex align-items-end align-items-md-center pt-2 pt-md-0 px-3 px-md-0">
    
 <RouterLink
  v-if="studentStore.studentDetails?.id"
  :to="`/student-dashboard/profile/${studentStore.studentDetails.id}`"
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
<div v-if="backurls.includes($route.path)" class="container-fluid bg-light px-4 pt-3">
  <button @click="$router.push('/student-dashboard')" class="btn btn-outline-dark mb-3">
    &larr; Back to Dashboard
  </button>
  </div>
  <div v-if="backurlname.includes($route.name)" class="container-fluid bg-light px-4 pt-3">
  <button @click="$router.back()" class="btn btn-outline-dark mb-3">
    &larr; Back
  </button>
  </div>
<RouterView v-slot="{ Component,route }">
    <transition name="fade" mode="out-in">
      <component :is="Component" :key="route.path"/>
    </transition>
</RouterView>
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
