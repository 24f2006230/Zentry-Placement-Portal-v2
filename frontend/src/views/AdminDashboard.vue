<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import CompaniesList from '@/components/companies-list.vue';
import DrivesList from '@/components/drives-list.vue';
import { ref, onMounted } from 'vue';

const authStore = useAuthStore();
const router = useRouter();
const companies = ref([]);
const drives = ref([]);

async function handleResponse({ id, action, subject }){
if (subject =='company'){
    try {
      const response = await fetch('http://127.0.0.1:5000/admin/action', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({ company_id: id, action: action })
    })
    if (response.ok) {
    loadCompanies();
  } else {
    console.error('Failed to respond to backend');
  };
  } 
  catch (error) {
    console.error('Error responding to backend', error);
  }
}
if (subject === 'drive') {
    try {
      const response = await fetch('http:////127.0.0.1:5000/admin/action ',{
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ drive_id: id, action: action })
    });
  } catch (error) {
    console.error('Error responding to backend', error);  
  }
  if (response.ok) {
    loadDrives();
  } else {
    console.error('Failed to respond to backend');
  }
};
}


async function loadPendings(obj) {
  if (obj === 'companies') {
  try {
    const response = await fetch(`http://127.0.0.1:5000/admin/pending/${obj}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });
    if (response.ok) {
      const data = await response.json();
      companies.value = data.companies;
    } else {
      console.error('Failed to fetch companies');
    }
  } catch (error) {
    console.error('Error fetching companies:', error);
  }
}
else if (obj === 'drives') {
  try {
    const response = await fetch(`http://127.0.0.1:5000/admin/pending/${obj}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });
    if (response.ok) {
      const data = await response.json();
      drives.value = data.drives;
    } else {
      console.error('Failed to fetch drives');
    }
  } catch (error) {
    console.error('Error fetching drives:', error);
  }
}
}


function logout() {
  authStore.clearUser();
  router.push('/');
}

onMounted(() => {
  loadPendings('companies');
  loadPendings('drives');
});
</script>

<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
  <div class="app-layout">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand nav-link px-3 py-1" to="/admin-dashboard" style="font-family: 'Trebuchet MS'" >Zentry Admin</RouterLink>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <button class="btn btn-primary ms-auto nav-item" @click="logout">Logout</button>
        </div>
      </div>
    </nav>
    </div> 

    
    <Companies-list :companies="companies" :user_role="authStore.role"
      @respond-company="handleResponse"></Companies-list>
    
    <DrivesList :drives="drives" 
      @respond-drives="handleResponse"></DrivesList>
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
.navbar{
  background-color: rgb(35, 35, 35) !important;
  margin: 10px 10px 0px 10px;
  border-radius:10px;
}
.nav-link {
  color: whitesmoke;
}

</style>