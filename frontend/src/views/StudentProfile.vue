<template>
  <div class="container mt-4 mb-5">
    <div class="mb-4">
      <button @click="$router.back()" class="btn btn-outline-dark">
        &larr; Go Back
      </button>
    </div>
    <div v-if="student" class="row">
      <div class="col-12 col-md-4 mb-4">
        <div class="card border-dark shadow-sm ">
          <div class="card-body text-center d-flex flex-column align-items-center justify-content-center">
            
            <div class="bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center mb-3" style="width: 120px; height: 120px; font-size: 3rem;">
              {{ getInitials(student.fname, student.lname) }}
            </div>
            
            <h3 class="card-title mb-1">{{ student.fname }} {{ student.lname }}</h3>
            <p class="text-muted mb-3">@{{ student.username }}</p>
            
            <span :class="['badge rounded-pill px-3 py-2 mb-4', student.blacklisted === 'yes' ? 'bg-danger' : 'bg-success']">
              {{ student.blacklisted === 'yes' ? 'Blacklisted' : 'Active Student' }}
            </span>

            <div class="w-100 d-grid gap-2 mt-auto">
              <button class="btn rounded-pill" v-if="authStore.userRole === 'admin'"
                :class="['btn', student.blacklisted === 'yes' ? 'btn-success' : 'btn-outline-danger']"
                @click="toggleBlacklist"
              >
                {{ student.blacklisted === 'yes' ? 'Unblacklist Student' : 'Blacklist Student' }}
              </button>
               <button v-if="authStore.userRole === 'student'" type="button" class="btn btn-primary rounded-pill" data-bs-toggle="modal" @click="resetEditForm" data-bs-target="#editProfileModal">
      Edit Profile
    </button>
    <a v-if="student.cv_filename":href="`http://127.0.0.1:5000/static/uploads/cv/${student.cv_filename}`" target="_blank" class="btn btn-outline-primary rounded-pill px-4">
    View CV
  </a>
  <button v-if="authStore.userRole === 'student'"
    @click="triggerExport" 
    :disabled="isLoading || !student.id"
    class="btn rounded-pill btn-dark"
  >
    {{ isLoading ? 'Starting Export...' : 'Export History to CSV' }}
  </button>
            </div>
          </div>
        </div>
      </div>

      <div class="col-12 align-self-start col-md-8">
        <div class="card border-dark shadow-sm mb-4">
          <div class="card-header bg-dark text-white">
            <h5 class="mb-0">Personal Information</h5>
          </div>
          <div class="card-body">
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Full Name</div>
              <div class="col-sm-8 fw-semibold">{{ student.fname }} {{ student.lname }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Email Address</div>
              <div class="col-sm-8">{{ student.email }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Phone Number</div>
              <div class="col-sm-8">{{ student.contact || 'Not provided' }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Education</div>
              <div class="col-sm-8">{{ student.education || 'Not provided' }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Skills</div>
              <div class="col-sm-8">{{ student.skills || 'Not provided' }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Experience</div>
              <div class="col-sm-8">{{ student.experience || 'Not provided' }}</div>
            </div>
          </div>
        </div>
        <div class="card border-dark shadow-sm mt-4 mb-4">
  <div class="card-header bg-dark text-white">
    <h5 class="mb-0">Application History</h5>
  </div>
  <div class="card-body p-0">
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead class="table-light">
          <tr>
            <th scope="col" class="ps-4 py-3 text-muted">Company Name</th>
            <th scope="col" class="py-3 text-muted">Drive Name</th>
            <th scope="col" class="py-3 text-muted">Job Title</th>
            <th scope="col" class="pe-4 py-3 text-end text-muted">Status</th>
          </tr>
        </thead>
        <tbody class="border-top-0">
          
          <template v-if="studentStore.applications && studentStore.applications.length > 0">
            <tr v-for="app in studentStore.applications" :key="app.id">
              <td class="ps-4 fw-semibold text-dark">{{ app.company_name }}</td>
              <td class="text-muted">{{ app.drive_title }}</td>
              <td class="text-muted">{{ app.job_title }}</td>
              <td class="pe-4 text-end">
                <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{
                        'bg-warning': app.status.toLowerCase() === 'shortlisted', 
                        'bg-success': app.status.toLowerCase() === 'selected', 
                        'bg-danger': app.status.toLowerCase() === 'rejected',
                        'bg-secondary': app.status.toLowerCase()==='pending'
                      }">
                  {{ app.status }}
                </span>
              </td>
            </tr>
          </template>

          <tr v-else>
            <td colspan="4" class="text-center text-muted py-5">
              <i class="bi bi-file-earmark-text fs-4 d-block mb-2"></i>
              You haven't applied to any drives yet.
            </td>
          </tr>
          
        </tbody>
      </table>
    </div>
  </div>
</div>
        </div>
    </div>

    <div v-else class="alert alert-warning text-center">
      Student profile could not be found.
    </div>
    <div class="modal fade" id="editProfileModal" tabindex="-1" aria-labelledby="editProfileModalLabel" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-dark shadow-sm">
          
          <div class="modal-header border-bottom-0 bg-light py-3">
            <h5 class="modal-title fw-semibold text-dark" id="editProfileModalLabel">Edit Profile Information</h5>
          </div>

          <div class="modal-body px-10 py-4">
            <form @submit.prevent="handleSave">
              <div class="mb-3">
                <label for="studentName" class="form-label text-muted small fw-medium mb-1">Username</label>
                <input type="text" id="studentName" class="form-control" :placeholder="student?.username" disabled>
                <p class="form-text text-muted">Username cannot be changed.</p>
              </div>
              <div class="mb-3">
                <label for="fname" class="form-label text-muted small fw-medium mb-1">First Name</label>
                <input type="text" id="fname" class="form-control" v-model="editForm.fname" required>
              </div>
              <div class="row mb-3">
                <div class="col-md-6">
                  <label for="lname" class="form-label text-muted small fw-medium mb-1">Last Name</label>
                  <input type="text" id="lname" class="form-control" v-model="editForm.lname" required>
                </div>
                <div class="col-md-6 mt-3 mt-md-0">
                  <label for="contactNumber" class="form-label text-muted small fw-medium mb-1">Contact Number</label>
                  <input @input="Validation" type="text" id="contactNumber" class="form-control" v-model="editForm.contact" required>
                  <p v-if="contactError" class="form-text text-danger">{{ contactError }}</p>
                </div>
              </div>
              <div class="mb-3">
                <label for="email" class="form-label text-muted small fw-medium mb-1">Email</label>
                <input @input="Validation" type="email" id="email" class="form-control"  v-model="editForm.email" required>
                <p v-if="emailError" class="form-text text-danger">{{ emailError }}</p>
              </div>
              <div class="mb-4">
                <label for="skills" class="form-label text-muted small fw-medium mb-1">Skills</label>
                <input type="text" id="skills" class="form-control" v-model="editForm.skills" required>
              </div>
              <div class="mb-3">
                <label for="education" class="form-label text-muted small fw-medium mb-1">Education</label>
                <input type="text" id="education" class="form-control"  v-model="editForm.education" required>
              </div>
               <div class="mb-3">
                <label for="experience" class="form-label text-muted small fw-medium mb-1">Experience</label>
                <input type="text" id="experience" class="form-control"  v-model="editForm.experience" required>
              </div>
              <div class="mb-3">
                <label for="cvUpload" class="form-label text-muted small fw-medium mb-1">Upload CV (PDF, DOCX)</label>
                <input type="file" id="cvUpload" class="form-control" @change="handleFileChange" accept=".pdf,.doc,.docx">
                <p v-if="student?.cv_filename" class="form-text text-muted mb-0 mt-1">
                  Current File: {{ student.cv_filename }}
                </p>
              </div>
              <div class="d-flex justify-content-end gap-2 border-top pt-3 mt-4">
                <button type="button" class="btn btn-outline-dark rounded-pill px-4" data-bs-dismiss="modal" @click="$event.target.blur()">Cancel</button>
                <button type="submit" class="btn btn-primary rounded-pill px-4" @click="$event.target.blur()">Save Changes</button>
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
import { ref, onMounted ,watch } from 'vue';
import { useRoute ,useRouter } from 'vue-router';
import { useAuthStore ,useStudentStore } from '@/stores/store';
import { toast } from 'vue3-toastify';

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();
const studentStore = useStudentStore();
const student = ref(null);
const contactError = ref('');
const emailError = ref('');
const isLoading = ref(false);
let validationTimeout = null;

function getInitials(fname, lname) {
  if (!fname && !lname) return '?';
  return `${(fname || '').charAt(0)}${(lname || '').charAt(0)}`.toUpperCase();
}
const editForm = ref({
  fname: '',
  lname: '',
  contact: '',
  email: '',
  skills: '',
  education: '',
  experience: ''
});
const fetchStudentProfile = async () => {
  const urlStudentId = route.params.id;
  if (!urlStudentId) return;

  try {
    const response = await fetch(`http://127.0.0.1:5000/student/profile/${urlStudentId}`, {
      headers: { 'Authorization': `Bearer ${authStore.auth_token}` }
    });

    if (response.ok) {
      const data = await response.json();
      student.value = data.student || data;
      await studentStore.studentsApplications(urlStudentId);
    } else {
      toast.error("Failed to load student profile");
    }
  } catch (error) {
    console.error("Error fetching student:", error);
    toast.error("Network error");
  }
};
function Validation() {
  clearTimeout(validationTimeout)
  validationTimeout = setTimeout(async () => {
    if (!editForm.value.contact && !editForm.value.email) return;
    try {
      const response = await fetch('http://127.0.0.1:5000/validate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: '',
          email: editForm.value.email,
          contact: editForm.value.contact,
          website: '',
          current_student_id: student.value?.id
        })
      });

      const data = await response.json();

      if (response.ok) {
        contactError.value = data.contactError || '';
        emailError.value = data.emailError || '';
      }
    } catch (error) {
      console.error("Validation failed:", error);
    }
  }, 200);
};

const selectedCV = ref(null);

const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedCV.value = file;
  }
};

const handleSave = async () => {
  authStore.startLoading();
  try {
    const formData = new FormData();
    for (const key in editForm.value) {
      formData.append(key, editForm.value[key]);
    }
    if (selectedCV.value) {
      formData.append('cv', selectedCV.value);
    }
    const response = await fetch(`http://127.0.0.1:5000/student/profile/update/${route.params.id}`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: formData
    });

    if (response.ok) {
      toast.success("Profile updated successfully");
      const modalElement = document.getElementById('editProfileModal');
      const modalInstance = bootstrap.Modal.getInstance(modalElement);
      await fetchStudentProfile();
      if (modalInstance) modalInstance.hide();
    } else {
      const errorData = await response.json();
      throw new Error(errorData.message || "Failed to update");
    }
  } catch (error) {
    console.error("Failed to update profile", error);
    toast.error("Update failed: " + error.message);
  } finally {
    authStore.stopLoading();
  }
};

const resetEditForm = () => {
  editForm.value = {
    fname: student.value.fname || '',
    lname: student.value.lname || '',
    contact: student.value.contact || '',
    email: student.value.email || '',
    skills: student.value.skills || '',
    education: student.value.education || '',
    experience: student.value.experience || ''
  };
  contactError.value = '';
  emailError.value = '';
};



async function toggleBlacklist() {
  const action = student.value.blacklisted === 'yes' ? 'unblacklist' : 'blacklist';
  
  try {
    const response = await fetch('http://127.0.0.1:5000/user/blacklist', {
      method: 'POST',
      body: JSON.stringify({
        "username": student.value.username,
        "status": action
      }),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success(`Student successfully ${action}ed`);
      student.value.blacklisted = action === 'blacklist' ? 'yes' : 'no';
    } else {
      toast.error("Failed to update status");
    }
  } catch (e) {
    toast.error("Network Error");
  }
}
async function handleDelete() {
  if (!confirm("Are you sure you want to delete this student account? This action cannot be undone.")) {
    return;
  }
  authStore.startLoading();
  try {
    const response = await fetch(`http://127.0.0.1:5000/student/profile/${student.value.id}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });
    if (response.ok) {
       toast.success("Student account deleted successfully");
       const modalElement = document.getElementById('editProfileModal');
       const modalInstance = bootstrap.Modal.getInstance(modalElement);
       if (modalInstance) {
      modalInstance.hide();
      studentStore.clearStudentDetails();
      authStore.clearUser();
      router.push('/');
      }
    } else {
      toast.error("Failed to delete student account");
    }
  } catch (error) {
    console.error("Error deleting student account:", error);
    toast.error("An error occurred while deleting the student account");
  }
  authStore.stopLoading();
}


const triggerExport = async () => {
  if (!student.value.id) {
    console.error("Cannot export: Student ID is missing from the store.");
    return;
  }
  isLoading.value = true;
  try {
    const response = await fetch(`http://127.0.0.1:5000/export/csv/student/${student.value.id}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });
    const data = await response.json();
    if (response.status === 202) {
      alert(data.message);
    } else {
      alert(data.message || "Something went wrong triggering the export.");
    }
  } catch (error) {
    console.error("Error triggering CSV export:", error);
    alert("Network error occurred.");
  } finally {
    isLoading.value = false;
    studentStore.fetchNotifications();
  }
};



onMounted(() => {
  fetchStudentProfile();
});
watch(
  () => studentStore.studentDetails,
  async (newDetails) => {
    
    if (!route.params.id && newDetails && newDetails.id) {
      student.value = newDetails;
      
      await studentStore.studentsApplications(newDetails.id);
    }
  },
  { immediate: true }
);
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