<template>
  <div class="container-fluid min-vh-100 bg-light p-4 m-0">
    <div class="app-layout">
      <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
        <div class="container-fluid">
          <RouterLink class="navbar-brand nav-link px-3 py-1" to="/admin-dashboard" style="font-family: 'Trebuchet MS'">Zentry Admin</RouterLink>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="navbarNav">
            <div class="container-fluid light d-flex align-items-center px-3 py-1">
              <form class="d-flex" role="search">
                <input class="form-control me-2" v-model="searchQuery" type="search" placeholder="Search"/>
                <button class="btn btn-secondary" @click.prevent="handleSearch">Search</button>
              </form>
            </div>
            <button class="btn btn-primary ms-auto nav-item" @click="logout">Logout</button>
          </div>
        </div>
      </nav>
      <br>
      
      <div v-if="backurls.includes($route.path)" class="container-fluid bg-light px-4 pt-3">
        <button @click="$router.push('/admin-dashboard')" class="btn btn-outline-dark mb-3">
          &larr; Back to Dashboard
        </button>
      </div>

      <div v-if="dashRouteNames.includes($route.name)" class="container">
        <div class="container-fluid bg-light p-4">
          <div class="row">
            <div class="col-12 col-md-6 col-lg-3 mb-3">
              <div class="card border-dark text-center hover-card h-100">
                <div class="card-body">
                  <h3 class="card-title">Total Students</h3>
                  <h5 class="card-text">{{ countStore.studentCount }}</h5>
                  <RouterLink class="btn btn-primary" to="/admin-dashboard/view/students">View</RouterLink>
                </div>
              </div>
            </div>

            <div class="col-12 col-md-6 col-lg-3 mb-3">
              <div class="card border-dark text-center hover-card h-100">
                <div class="card-body">
                  <h3 class="card-title">Total Companies</h3>
                  <h5 class="card-text">{{ countStore.companyCount }}</h5>
                  <RouterLink class="btn btn-primary" to="/admin-dashboard/view/companies">View</RouterLink>
                </div>
              </div>
            </div>

            <div class="col-12 col-md-6 col-lg-3 mb-3">
              <div class="card border-dark text-center hover-card h-100">
                <div class="card-body">
                  <h3 class="card-title">Total Drives</h3>
                  <h5 class="card-text">{{ countStore.driveCount }}</h5>
                  <RouterLink class="btn btn-primary" to="/admin-dashboard/view/drives">View</RouterLink>
                </div>
              </div>
            </div>

            <div class="col-12 col-md-6 col-lg-3 mb-3">
              <div class="card border-dark text-center hover-card h-100">
                <div class="card-body">
                  <h3 class="card-title">Applications</h3>
                  <h5 class="card-text">{{ countStore.applicationsCount }}</h5>
                  <RouterLink class="btn btn-primary" to="/admin-dashboard/view/applications">View</RouterLink>
                </div>
              </div>
            </div>
          </div>
        </div>

        <CompaniesList :companies="companies" :user_role="authStore.role" @respond-company="handleResponse"></CompaniesList>
        
        <DrivesList :drives="drives">
          <template #actions="{drive}">
            <div class="d-flex gap-2 m-0">
              <RouterLink class="btn btn-primary" :to="`/admin-dashboard/drive/${drive.id}`" @click="toast.info('Scroll for details')">Info</RouterLink>
              <button 
                type="button" 
                @click="handleResponse({id: drive.id, action: 'approve', subject: 'drive'})" 
                class="btn btn-outline-success">
                Approve
              </button>
              <button 
                type="button" 
                @click="handleResponse({id: drive.id, action: 'reject', subject: 'drive'})" 
                class="btn btn-outline-danger">
                Reject
              </button>
            </div>
          </template>
        </DrivesList>
      </div>

      <div v-if="isModalOpen" class="modal fade show d-block" tabindex="-1" style="background-color: rgba(0,0,0,0.5); z-index: 1050;">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title text-capitalize">
                Confirm {{ pendingAction?.action }} for {{ pendingAction?.subject }}
              </h5>
              <button type="button" class="btn-close" @click="closeModal" aria-label="Close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label for="feedbackInput" class="form-label">Admin Feedback / Reason</label>
                <textarea 
                  id="feedbackInput"
                  v-model="feedbackText" 
                  class="form-control" 
                  rows="4" 
                  placeholder="Required: Please explain your decision..."
                  required>
                </textarea>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeModal">Cancel</button>
              <button type="button" class="btn btn-primary" @click="submitResponse">Confirm & Submit</button>
            </div>
          </div>
        </div>
      </div>
      <RouterView v-slot="{ Component, route }">
        <transition name="fade" mode="out-in">
          <component :is="Component" :key="route.path"/>
        </transition>
      </RouterView>

    </div>
  </div>
</template>

<script setup>
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore, useCountStore } from '@/stores/store';
import CompaniesList from '@/components/companies-list.vue';
import DrivesList from '@/components/drives-list.vue';
import { ref, onMounted } from 'vue';
import { toast } from 'vue3-toastify';

const authStore = useAuthStore();
const countStore = useCountStore();
const router = useRouter();
const route = useRoute();
const companies = ref([]);
const drives = ref([]);
const searchQuery = ref('');

const backurls = ['/admin-dashboard/view/companies', '/admin-dashboard/view/drives', '/admin-dashboard/view/students', '/admin-dashboard/view/applications', '/admin-dashboard/search'];
const dashRouteNames = ['admin-dashboard', 'admin-drive-info'];

const isModalOpen = ref(false);
const feedbackText = ref('');
const pendingAction = ref(null);

async function handleSearch() {
  if (searchQuery.value.trim() === '') {
    toast.error('Please enter a search query.');
    return;
  }
  router.push({ name: 'admin-search', query: { q: searchQuery.value } });
}

function handleResponse({ id, action, subject }) {
  pendingAction.value = { id, action, subject };
  if (action === 'reject') {
    isModalOpen.value = true;
  } else if (action === 'approve') {
    submitResponse();
  }
}


function closeModal() {
  isModalOpen.value = false;
  feedbackText.value = '';
  pendingAction.value = null;
}


async function submitResponse() {
    if (!feedbackText.value.trim() && pendingAction.value.action !== 'approve') {
        toast.error('Feedback is required.');
        return;
    }

    const { id, action, subject } = pendingAction.value;
    const feedback = feedbackText.value;

    authStore.startLoading();

    try {
        if (subject === 'company') {
            const response = await fetch('http://127.0.0.1:5000/admin/action', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${authStore.auth_token}`
                },
                body: JSON.stringify({ company_id: id, action: action, feedback: feedback })
            });
            if (response.ok) {
                if (action === 'reject') {
                    closeModal();
                    toast.success('Company Rejected');
                } else if (action === 'approve') {
                    toast.success('Company Approved');
                }
                
                await loadPendings('companies');
                await countStore.loadCounts();
            } else {
                console.error('Failed to respond to backend');
            }
        } 
        else if (subject === 'drive') {
            const response = await fetch('http://127.0.0.1:5000/admin/action', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${authStore.auth_token}`
                },
                body: JSON.stringify({ drive_id: id, action: action, feedback: feedback })
            });

            if (response.ok) {
                if (action === 'reject') {
                    closeModal();
                    toast.success('Drive Rejected');
                } else if (action === 'approve') {
                    toast.success('Drive Approved');
                }
                await loadPendings('drives');
                await countStore.loadCounts();
            } else {
                console.error('Failed to respond to backend');
            }
        }
    } catch (error) {
        toast.error('Error responding to backend', error);
    } finally {
        authStore.stopLoading();
    }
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
  } else if (obj === 'drives') {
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

onMounted(async () => {
  await loadPendings('companies');
  await loadPendings('drives');
  await countStore.loadCounts();
});
</script>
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
.hover-card {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.hover-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
}

</style>