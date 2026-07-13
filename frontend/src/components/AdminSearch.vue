
<script setup>
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/store';
import { ref, watch, computed } from 'vue';
import { toast } from 'vue3-toastify';

const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();

const searchResults = ref({
  students: [],
  companies: []
});

const hasResults = computed(() => {
  return (searchResults.value.students?.length > 0) || (searchResults.value.companies?.length > 0);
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
        students: data.students || [],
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

async function handleStatus(username, action) {
  try {
    const response = await fetch('http://127.0.0.1:5000/user/blacklist', {
      method: 'POST',
      body: JSON.stringify({
        "username": username,
        "status": action
      }),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success("Success");
      await fetchResults();
    } else {
      toast.error("Error");
    }
  } catch (e) {
    toast.error("Error");
  }
}

function viewStudentProfile(id) {
  router.push(`/admin-dashboard/student/${id}`);
}

function viewCompanyProfile(id) {
  router.push(`/admin-dashboard/company/${id}`);
}

watch(
  () => route.query.q,
  (newQuery) => {
    if (newQuery && newQuery.trim() !== '') {
      fetchResults();
    } else {
      searchResults.value = { students: [], companies: [] };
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

    <div v-if="hasResults">
      <div v-if="searchResults.students.length > 0" class="mb-5">
        <h4 class="border-bottom pb-2 mb-3 text-primary">Students</h4>
        <div class="row">
          <div v-for="student in searchResults.students" :key="student.id" class="col-12 col-md-6 col-lg-4 mb-3">
            <div class="card h-100 border-dark shadow-sm">
              <div class="card-body d-flex flex-column">
                <h5 class="card-title">{{ student.fname }} {{ student.lname }}</h5>
                <h6 class="card-subtitle mb-2 text-muted">{{ student.email }}</h6>
                <p class="card-text mb-3"><strong>Contact:</strong> {{ student.contact || 'N/A' }}</p>
                
                <div class="mt-auto d-flex gap-2">
                  <button class="btn btn-sm btn-primary flex-grow-1" @click="viewStudentProfile(student.id)">
                    View Profile
                  </button>
                  <button 
                    :class="['btn btn-sm flex-grow-1', student.is_blacklisted=='yes' ? 'btn-danger' : 'btn-outline-danger']"
                    @click="handleStatus(student.username, student.is_blacklisted=='yes' ? 'unblacklist' : 'blacklist')"
                  >
                    {{ student.is_blacklisted=='yes' ? 'Blacklisted' : 'Blacklist' }}
                  </button>
                </div>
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
                  <button 
                    :class="['btn btn-sm flex-grow-1', company.is_blacklisted=='yes' ? 'btn-danger' : 'btn-outline-danger']"
                    @click="handleStatus(company.username, company.is_blacklisted=='yes' ? 'unblacklist' : 'blacklist')"
                  >
                    {{ company.is_blacklisted ? 'Blacklisted' : 'Blacklist' }}
                  </button>
                </div>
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