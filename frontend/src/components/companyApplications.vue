<script setup>
import { useRouter ,useRoute } from 'vue-router';
import { useAuthStore , useCompanyStore } from '@/stores/auth';
import { onMounted , ref } from 'vue';
import { toast } from 'vue3-toastify';

const selectedApplication = ref(null);
const newStatus = ref('');
const feedback=ref('');

const openApplicationInfo = (application) => {
  selectedApplication.value = application;
  newStatus.value = application.status; 
  feedback.value = '';
};
const route=useRoute();
const router=useRouter();
const companyStore=useCompanyStore();
const authStore=useAuthStore();
const applicationsList= ref([])

const updateStatus = async () => {
  if (!selectedApplication.value || !newStatus.value) return;

  try {
    const response = await fetch(`http://127.0.0.1:5000/applications/${selectedApplication.value.id}/status`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${companyStore.auth_token}`
      },
      body: JSON.stringify({ status: newStatus.value ,feedback:feedback.value })
    });

    if (response.ok) {
      const index = applicationsList.value.findIndex(app => app.id === selectedApplication.value.id);
      if (index !== -1) {
        applicationsList.value[index].status = newStatus.value;
        selectedApplication.value.status = newStatus.value;
        toast.success("Application status upated successfully")
        
      }
    } else {
      toast.error("Failed to update status");
    }
  } catch (error) {
    console.error("Error updating status:", error);
  }
};

onMounted(async () => {
    applicationsList.value = await companyStore.loadApplicationsOfDrive(route.params.drive_id) || [];
});
</script>

<template>
<div class="container mt-4 mb-5">
   <div class="modal fade" id="applicationModal" tabindex="-1" aria-labelledby="applicationModalLabel" aria-hidden="true">
  <div class="modal-dialog modal-lg modal-dialog-centered">
    <div class="modal-content border-0 shadow">
      
      <div class="modal-header bg-light border-bottom-0">
        <h5 class="modal-title fw-bold" id="applicationModalLabel">Review Application</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
      </div>

      <div class="modal-body p-4 p-md-5" v-if="selectedApplication">
        
        <h5 class="fw-semibold mb-4">Student Information</h5>
        <div class="row g-3 mb-5">
          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Student Name</label>
            <input type="text" class="form-control bg-light" :value="`${selectedApplication.student_fname} ${selectedApplication.student_lname || ''}`" readonly>
          </div>
          
          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Contact</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_contact || 'N/A'" readonly>
          </div>
          
          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Email</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_email || 'N/A'" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Date of Birth</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_dob || 'N/A'" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Education</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_education || 'N/A'" readonly>
          </div>

          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Skills</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_skills || 'None'" readonly>
          </div>

          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Experience</label>
            <textarea class="form-control bg-light" rows="2" readonly :value="selectedApplication.student_experience || 'None'"></textarea>
          </div>
        </div>

        <hr class="mb-4">

        <h5 class="fw-semibold mb-4">Application Details</h5>
        <div class="row g-3">
          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Job Title</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.job_title" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Application Date</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.date" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Drive ID</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.drive_id" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Current Status</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.status" readonly>
          </div>

          <div class="col-md-6 d-flex align-items-end">
            <a :href="`http://127.0.0.1:5000/resumes/${selectedApplication.cv_filename}`" target="_blank" class="btn btn-outline-secondary w-100" :class="{'disabled': !selectedApplication.cv_filename}">
              View Resume
            </a>
          </div>
          <div class="col-12">
          <label class="form-label fw-bold small text-dark mb-1">Feedback</label>
          <textarea class="form-control bg-light" v-model="feedback"rows="3"placeholder="Enter feedback for the student (optional)..."> 
          </textarea>
        </div>
          <div class="col-md-6 mt-4">
            <label class="form-label fw-bold small text-dark mb-1">Update Status</label>
            <div class="d-flex gap-2">
              <select class="form-select" v-model="newStatus">
                <option value="Pending">Pending</option>
                <option value="Selected">Selected</option>
                <option value="Rejected">Rejected</option>
                <option value="Shortlisted">Shortlisted</option>
              </select>
              <button type="button"  class="btn btn-dark px-4" @click="updateStatus" data-bs-dismiss="modal">
                Update
              </button>
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>
</div>
  <div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table style="text-align: center;" class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th style="text-align: left;" scope="col" class="w-25 ps-4 py-3 text-muted">Student Name</th>
              <th scope="col" class="py-3 text-muted">Status</th>
              <th scope="col" class="py-3 text-muted">Actions</th>
            </tr>
          </thead>
         <tbody class="border-top-0">
            <tr v-for="application in applicationsList" :key="application.id">
              <td style="text-align: left;" class="ps-4 fw-semibold text-dark">
                {{ application.student_fname }} {{ application.student_lname }}
              </td>
              <td>
                <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{'bg-secondary': application.status === 'Pending', 'bg-success': application.status === 'Selected', 'bg-danger': application.status === 'Rejected', 'bg-warning': application.status === 'Shortlisted'}">
                  {{ application.status }}
                </span>
              </td>
               <td><button class="btn btn-sm btn-primary px-4 rounded-pill" data-bs-toggle="modal" data-bs-target="#applicationModal" @click="openApplicationInfo(application)">
    Review
  </button>
</td></tr>
<tr v-if="!applicationsList || applicationsList.length === 0">
               <td colspan="5" class="text-center text-muted py-5">
                   <i class="bi bi-file-earmark-text fs-4 d-block mb-2"></i>
                   No applications found.
               </td>
            </tr>
          </tbody>
        </table>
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