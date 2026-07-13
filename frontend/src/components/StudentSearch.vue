
<script setup>
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore ,useStudentStore } from '@/stores/store';
import { ref, watch, computed } from 'vue';
import { toast } from 'vue3-toastify';

const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();
const studentStore=useStudentStore();

const searchResults = ref({
  drives: [],
  companies: []
});

const hasResults = computed(() => {
  return (searchResults.value.drives?.length > 0) || (searchResults.value.companies?.length > 0);
});

async function fetchResults() {
  try {
    const response = await fetch(`http://127.0.0.1:5000/search?q=${route.query.q}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      const data = await response.json();
      searchResults.value = {
        drives: data.drives || [],
        companies: data.companies || []
      };
    } else {
      toast.error('Failed to fetch search results');
    }
  } catch (error) {
    console.error(error);
    toast.error('Network error while searching');
  }
}

function viewCompanyProfile(companyId) {
  router.push(`/company-profile/${companyId}`);
}

watch(
  () => route.query.q,
  (newQuery) => {
    if (newQuery && newQuery.trim() !== '') {
      fetchResults();
    } else {
      searchResults.value = { drives: [], companies: [] };
    }
  },
  { immediate: true }
);
</script>
<template>
  <div class="container mt-4 mb-5">
    <h2 class="mb-4">Search Results for "{{ route.query.q }}"</h2>

    <div v-if="route.query.q && !hasResults" class="alert alert-secondary" role="alert">
      No matches found for "{{ route.query.q }}". Try a different search term.
    </div>
    <div class="row">
  <div class="col-12 col-md-6 mb-4" v-for="drive in searchResults.drives" :key="drive.id">
    
    <div class="card h-100 shadow-sm border-dark">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <h4 class="card-title fw-bold mb-0">{{ drive.title }}</h4>
          <span class="badge rounded-pill px-4 py-2 text-capitalize"
          :class="{'bg-success': drive.status_of_drive === 'active', 'bg-primary': drive.status_of_drive === 'upcoming', 'bg-secondary': drive.status_of_drive === 'closed'}">
      {{ drive.status_of_drive }}
    </span>
        </div>

        <div class="text-muted mb-3 d-flex align-items-center">
          <i class="bi bi-calendar3 me-2"></i> 
          <span>Start Date: {{ drive.start_date || 'TBD' }}</span>
        </div>
        <div class="text-muted mb-3 d-flex align-items-center">
          <i class="bi bi-calendar3 me-2"></i> 
          <span>Deadline: {{ drive.deadline || 'TBD' }}</span>
        </div>

        <p class="card-text text-secondary" style="min-height: 48px;">
          {{ drive.description || 'No description provided.' }}
        </p>
      </div>

      <div class="card-footer bg-white border-top-0 pt-0 pb-3 px-3">
        <div class="d-flex gap-2">
    
            <RouterLink :to="`/student-dashboard/home/drive/${drive.id}`" class="btn btn-primary rounded-pill px-5">
              View Details
            </RouterLink>
            <template v-if="drive?.status_of_drive === 'active'">
    <button 
      v-if="studentStore.hasAppliedToDrive(drive.id)" 
      disabled
      class="btn btn-secondary rounded-pill px-5"
    >
      Applied
    </button>
    
    <button 
      v-else
      @click="studentStore.applyForDrive(drive.id)"
      class="btn btn-success rounded-pill px-5"
    >
      Apply
    </button>
    
  </template>
<template v-else-if="drive?.status_of_drive === 'upcoming'">
  <button 
  v-if="studentStore.reminderActive(drive.id)" 
  disabled 
  class="btn btn-outline-secondary rounded-pill px-5"
>
  Reminder Active
</button>
 <button 
 v-else
    @click="studentStore.setReminder(drive.id)"
    class="btn btn-outline-primary rounded-pill px-5"
  >Set Reminder
  </button>
</template>
        </div>
      </div>

    </div>
    
  </div>
</div>
    <div v-if="searchResults.companies.length > 0" class="mb-5">
        <h4 class="border-bottom pb-2 mb-3 text-success">Companies</h4>
        <div class="row">
          <div v-for="company in searchResults.companies" :key="company.id" class="col-12 col-md-6 col-lg-4 mb-3">
            <div class="card h-100 border-dark shadow-sm">
              <div class="card-body d-flex flex-column">
                <h5 class="card-title">{{ company.name }}</h5>
                <h6 class="card-subtitle mb-2 text-muted">{{ company.industry || 'Industry N/A' }}</h6>
                <p class="card-text mb-3 text-truncate">
                  <a v-if="company.website" :href="company.website" target="_blank">{{ company.website }}</a>
                  <span v-else class="text-muted">No website provided</span>
                </p>
                
                <div class="mt-auto d-flex gap-2">
                  <button class="btn btn-sm btn-success flex-grow-1" @click="viewCompanyProfile(company.id)">
                    View Company
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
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
</style>
