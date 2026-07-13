<template>
  <div class="container mt-4 mb-5">
    <div class="mb-4">
      <button @click="$router.back()" class="btn btn-outline-dark">
        &larr; Go Back
      </button>
    </div>
    <div v-if="company" class="row">
      <div class="col-12 col-md-4 mb-4">
        <div class="card border-dark shadow-sm h-100">
          <div class="card-body text-center d-flex flex-column align-items-center justify-content-center">
            
            <div class="bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center mb-3" style="width: 120px; height: 120px; font-size: 3rem;">
              {{ getInitials(company.name) }}
            </div>
            
            <h3 class="card-title mb-1">{{ company.name }}</h3>
            <p class="text-muted mb-3">{{ company.industry }}</p>
            
            <span  v-if="authStore.userRole === 'admin'" :class="['badge rounded-pill px-3 py-2 mb-4', company.blacklisted === 'yes' ? 'bg-danger' : 'bg-success']">
              {{ company.blacklisted === 'yes' ? 'Blacklisted' : 'Active Company' }}
            </span>

            <div  class="w-100 d-grid gap-2 mt-auto">
              <button  v-if="authStore.userRole === 'admin'" class="btn rounded-pill"
                :class="['btn', company.blacklisted === 'yes' ? 'btn-success' : 'btn-outline-danger']"
                @click="toggleBlacklist"
              >
                {{ company.blacklisted === 'yes' ? 'Unblacklist Company' : 'Blacklist Company' }}
              </button>
              <button v-if="authStore.userRole === 'company'" type="button" class="btn btn-primary rounded-pill" data-bs-toggle="modal" @click="resetEditForm" data-bs-target="#editProfileModal">
      Edit Profile
    </button>
              
              <button v-if="authStore.userRole === 'admin'" class="btn rounded-pill btn-primary" @click="visitWebsite">
                Visit Website
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="col-12 col-md-8">
        <div class="card border-dark shadow-sm mb-4">
          <div class="card-header bg-dark text-white">
            <h5 class="mb-0">Company Information</h5>
          </div>
          <div class="card-body">
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Company Name</div>
              <div class="col-sm-8 fw-semibold">{{ company.name }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">HR Representative</div>
              <div class="col-sm-8">{{ company?.hr_name }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Contact Number</div>
              <div class="col-sm-8">{{ company?.contact }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Contact Email</div>
              <div class="col-sm-8">{{ company?.email }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Website</div>
              <div class="col-sm-8">
                <a v-if="company.website" :href="company.website.startsWith('http') ? company.website : 'https://' + company.website" target="_blank">
                  {{ company.website }}
                </a>
                <span v-else>Not provided</span>
              </div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Approval Status</div>
              <div class="col-sm-8">
                <span class="rounded-pill" :class="['badge text-capitalize', company.approval_status === 'pending' ? 'bg-warning text-dark' : (company.approval_status === 'approved' ? 'bg-success' : 'bg-danger')]">
                  {{ company.approval_status }}
                </span>
              </div>
            </div>
            <div class="row">
              <div class="col-sm-4 text-muted">Job Posting Status</div>
              <div class="col-sm-8 text-capitalize">{{ company.job_posting_status }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="alert alert-warning text-center">
      Company profile could not be found.
    </div>
    <div class="modal fade" id="editProfileModal" tabindex="-1" aria-labelledby="editProfileModalLabel" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-dark shadow-sm">
          
          <div class="modal-header border-bottom-0 bg-light py-3">
            <h5 class="modal-title fw-semibold text-dark" id="editProfileModalLabel">Edit Profile Information</h5>
          </div>

          <div class="modal-body px-4 py-4">
            <form @submit.prevent="handleSave">
              <div class="mb-3">
                <label for="companyName" class="form-label text-muted small fw-medium mb-1">Username</label>
                <input type="text" id="companyName" class="form-control" :placeholder="company?.username" disabled>
                <p class="form-text text-muted">Username cannot be changed.</p>
              </div>
              
              <div class="mb-3">
                <label for="companyName" class="form-label text-muted small fw-medium mb-1">Company Name</label>
                <input type="text" id="companyName" class="form-control" v-model="editForm.name" required>
              </div>

              <div class="row mb-3">
                <div class="col-md-6">
                  <label for="hrName" class="form-label text-muted small fw-medium mb-1">HR Representative</label>
                  <input type="text" id="hrName" class="form-control" v-model="editForm.hr_name" required>
                </div>
                <div class="col-md-6 mt-3 mt-md-0">
                  <label for="contactNumber" class="form-label text-muted small fw-medium mb-1">Contact Number</label>
                  <input @input="Validation" type="text" id="contactNumber" class="form-control" v-model="editForm.contact" required>
                  <p v-if="contactError" class="form-text text-danger">{{ contactError }}</p>
                </div>
              </div>
              <div class="mb-3">
                <label for="industry" class="form-label text-muted small fw-medium mb-1">Contact Email</label>
                <input type="text" @input="Validation" id="email" class="form-control"  v-model="editForm.email" required>
                <p v-if="emailError" class="form-text text-danger">{{ emailError }}</p>
              </div>

              <div class="mb-3">
                <label for="industry" class="form-label text-muted small fw-medium mb-1">Industry</label>
                <input type="text" id="industry" class="form-control"  v-model="editForm.industry" required>
              </div>

              <div class="mb-4">
                <label for="website" class="form-label text-muted small fw-medium mb-1">Website URL</label>
                <input @input="Validation" type="text" id="website" class="form-control" v-model="editForm.website" required>
                <p v-if="websiteError" class="form-text text-danger">{{ websiteError }}</p>
              </div>
              <div class="mb-3">
                <label for="job_posting_status" class="form-label text-muted small fw-medium mb-1">Job Posting Status</label>
                <select id="job_posting_status" class="form-control"  v-model="editForm.job_posting_status" required>
                  <option value="">Select Status</option>
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>

              <div class="d-flex justify-content-end gap-2 border-top pt-3 mt-4">
                <button type="button" class="btn btn-outline-dark rounded-pill px-4" data-bs-dismiss="modal">Cancel</button>
                <button type="submit" class="btn btn-primary rounded-pill px-4">Save Changes</button>
                <button @click="handleDelete" class="btn btn-danger rounded-pill px-4">Delete Account</button>
              </div>

            </form>
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
console.log("1. Script setup started");
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore, useCompanyStore } from '@/stores/store';
import { toast } from 'vue3-toastify';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const companyStore = useCompanyStore();
const company = ref(null);
const loading = ref(true);
const contactError = ref('');
const websiteError = ref('');
const emailError = ref('');
let validationTimeout = null;

const editForm = ref({
  name: '',
  hr_name: '',
  contact: '',
  industry: '',
  website: '',
  job_posting_status: '',
  email:''
});

const handleSave = async () => {
  if (contactError.value || websiteError.value || emailError.value) {
    toast.error("Please fix the validation errors before saving.");
    return;
  }
  authStore.startLoading();
  try {
    const response = await fetch(`http://127.0.0.1:5000/company/profile/update/${route.params.id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify(editForm.value)
    });
    if (response.ok) {
  toast.success("Profile updated successfully");
  
 
  const modalElement = document.getElementById('editProfileModal');
  
 
  const modalInstance = bootstrap.Modal.getInstance(modalElement);
  if (modalInstance) {
    modalInstance.hide();
  }
  fetchCompanyProfile(); 
}
  } catch (error) {
    console.error("Failed to update profile", error);
  } finally {
    authStore.stopLoading();
  }
};

const resetEditForm = () => {
  editForm.value = {
    name: company.value.name || '',
    hr_name: company.value.hr_name || '',
    contact: company.value.contact || '',
    email: company.value.email || '',
    industry: company.value.industry || '',
    website: company.value.website || '',
    job_posting_status: company.value.job_posting_status || ''
  };
  contactError.value = '';
  websiteError.value = '';
  emailError.value = '';
};


function getInitials(name) {
  if (!name) return '?';
  const words = name.trim().split(' ');
  if (words.length > 1) {
    return `${words[0].charAt(0)}${words[1].charAt(0)}`.toUpperCase();
  }
  return name.substring(0, 2).toUpperCase();
}

async function fetchCompanyProfile() {
  try {
    const companyId = route.params.id; 
    
    const response = await fetch(`http://127.0.0.1:5000/company/profile/${companyId}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

 if (response.ok) {
  company.value = await response.json();
  editForm.value = {
        name: company.value.name || '',
        hr_name: company.value.hr_name || '',
        contact: company.value.contact || '',
        email: company.value.email || '',
        industry: company.value.industry || '',
        website: company.value.website || '',
        job_posting_status: company.value.job_posting_status || ''
      };
} else {
  toast.error("Failed to load company profile");
}
  } catch (error) {
    console.error(error);
    toast.error("Network error");
  } finally {
    loading.value = false;
  }
}

async function toggleBlacklist() {
  const action = company.value.blacklisted === 'yes' ? 'unblacklist' : 'blacklist';
  
  try {
    const response = await fetch('http://127.0.0.1:5000/user/blacklist', {
      method: 'POST',
      body: JSON.stringify({
        "username": company.value.username,
        "status": action
      }),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success(`Company successfully ${action}ed`);
      company.value.blacklisted = action === 'blacklist' ? 'yes' : 'no';
    } else {
      toast.error("Failed to update status");
    }
  } catch (e) {
    toast.error("Network Error");
  }
}

function visitWebsite() {
  if (company.value?.website) {
    let url = company.value.website;
    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      url = 'https://' + url;
    }
    window.open(url, '_blank');
  } else {
    toast.info("No website available for this company.");
  }
}

function Validation() {
  clearTimeout(validationTimeout)
  validationTimeout = setTimeout(async () => {
    if (!editForm.value.contact && !editForm.value.website) return;

    try {
      const response = await fetch('http://127.0.0.1:5000/validate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: '',
          email: '',
          contact: editForm.value.contact,
          website: editForm.value.website,
          cemail:editForm.value.email,
          current_company_id: company.value?.id
        })
      });

      const data = await response.json();

      if (response.ok) {
        contactError.value = data.contactError || '';
        websiteError.value = data.websiteError || '';
        emailError.value = data.emailError || '';
      }
    } catch (error) {
      console.error("Validation failed:", error);
    }
  }, 200);
};

async function handleDelete() {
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
       const modalElement = document.getElementById('editProfileModal');
       const modalInstance = bootstrap.Modal.getInstance(modalElement);
       if (modalInstance) {
      modalInstance.hide();
      companyStore.clearCompanyDetails();
      authStore.clearUser();
      router.push('/');
      }
    } else {
      toast.error("Failed to delete company account");
    }
  } catch (error) {
    console.error("Error deleting company account:", error);
    toast.error("An error occurred while deleting the company account");
  }
  authStore.stopLoading();
}

onMounted(() => {
  fetchCompanyProfile();
});
</script>

<style scoped>
.hover-card:hover {
  transform: translateY(-2px);
  transition: transform 0.2s ease-in-out;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>