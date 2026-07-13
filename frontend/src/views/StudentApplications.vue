<script setup>
import { useRouter ,useRoute } from 'vue-router';
import { useAuthStore , useStudentStore,useApplicatonStore } from '@/stores/store';
import { onMounted , ref } from 'vue';
import { toast } from 'vue3-toastify';

const route=useRoute();
const router=useRouter();
const studentStore=useStudentStore();
const authStore=useAuthStore();
const applicationsStore=useApplicatonStore();
const applicationsList= ref([])
const selectedApplication= ref(null);

onMounted(async () => {
  if (!studentStore.studentDetails) {
     await studentStore.setStudentDetails(authStore.auth_token);
  }
  
  await studentStore.studentsApplications();
  applicationsList.value = studentStore.applications || [];
  
  await applicationsStore.loadscheduledInterviews();
});

const openApplicationInfo = async (application) => {
  selectedApplication.value = application;
};
const getInterviewHistory = (applicationId) => {
    if (!applicationsStore.scheduledInterviews) return [];
    return applicationsStore.scheduledInterviews
        .filter(inv => inv.application_id === applicationId)
        .sort((a, b) => new Date(a.date) - new Date(b.date));
        
};

const WithdrawApplication = async (application) => {
  try {
    authStore.startLoading();
    const response = await fetch("http://127.0.0.1:5000/applications/delete", {
      method: "DELETE",
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({ application_id: application.id })
    });
    if (response.ok) {
      const data = await response.json();
      toast.success(data.message);
      
      await studentStore.studentsApplications();
      applicationsList.value = studentStore.applications || [];
    } else {
      const errorData = await response.json();
      toast.error(errorData.message || "Failed to withdraw");
    }
  } catch (error) {
    toast.error("An unexpected error occurred.");
  } finally {
    authStore.stopLoading();
  }
};
</script>

<template>
  <div class="container mt-4 mb-5">
    <div class="modal fade" id="applicationModal" tabindex="-1" aria-labelledby="applicationModalLabel" aria-hidden="true">
  <div class="modal-dialog modal-lg modal-dialog-centered">
    <div class="modal-content border-0 shadow">
      
      <div class="modal-header bg-light border-bottom-0">
        <h5 class="modal-title fw-bold" id="applicationModalLabel">Review Application</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"@click="$event.target.blur()"></button>
      </div>

      <div class="modal-body p-4 p-md-5" v-if="selectedApplication">
        <h5 class="fw-semibold mb-4">Application Details</h5>
        <div class="row g-3">
          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Job Title</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.job_title" readonly>
          </div>
          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Company Name</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.company_name" readonly>
          </div>

          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Application Date</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.date" readonly>
          </div>
          
          <div class="col-md-6">
            <label class="form-label fw-bold small text-dark mb-1">Current Status :</label>
            <span class="badge rounded-pill m-2 text-capitalize"
                      :class="{'bg-secondary': selectedApplication.status === 'Pending', 'bg-success': selectedApplication.status === 'Selected', 'bg-danger': selectedApplication.status === 'Rejected', 'bg-warning text-dark': selectedApplication.status === 'Shortlisted'}">
                  {{ selectedApplication.status }}
                </span>
          </div>
          <div class="col-12">
          <label class="form-label fw-bold small text-dark mb-1">Feedback</label>
          <textarea class="form-control bg-light" rows="3" readonly :value="selectedApplication.feedback"></textarea>
          </div>
          <div class="col-12 mt-4">
    <h6 class="fw-bold mb-3 border-bottom pb-2">Interview History</h6>
    <div v-if="getInterviewHistory(selectedApplication.id).length === 0" class="text-muted small">
        No interview records found for this candidate.
    </div>
    <ul v-else class="list-group list-group-flush shadow-sm rounded border">
        <li v-for="(interview, index) in getInterviewHistory(selectedApplication.id)" :key="index" class="list-group-item bg-light">
            <div class="d-flex justify-content-between align-items-center">
                <strong>{{ interview.round_name }}</strong>
                <span class="badge rounded-pill" :class="{'bg-success': interview.status === 'Completed', 'bg-warning text-dark': interview.status === 'Scheduled',
                 'bg-secondary': !['Completed', 'Scheduled'].includes(interview.status)}">
                    {{ interview.status }}
                </span>
            </div>
            <div class="small text-muted mt-1">
                <i class="bi bi-calendar-event me-1"></i> 
                {{ new Date(interview.date).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }) }}
            </div>
            <div class="small text-muted mt-1">
              Note : {{ interview.note }}
            </div>
            <div v-if="interview.feedback" class="mt-2 small border-top pt-2">
                <strong>Feedback:</strong> {{ interview.feedback }}
            </div>
        </li>
    </ul>
</div>
<div class="col-md-6 d-flex align-items-end" v-if="selectedApplication.ol_filename">
            <a :href="`http://127.0.0.1:5000/static/uploads/offerletter/${selectedApplication.ol_filename}`" target="_blank" class="btn btn-outline-secondary w-100" :class="{'disabled': !selectedApplication.ol_filename}">
              Offer Letter
            </a>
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
              <th style="text-align: left;" scope="col" class="w-25 ps-4 py-3 text-muted">Drive Title</th>
              <th scope="col" class="py-3 text-muted">Company Name</th>
              <th scope="col" class="py-3 text-muted">Position</th>
              <th scope="col" class="py-3 text-muted">Status</th>
              <th scope="col" class="py-3 text-muted pe-5">Actions</th>
            </tr>
          </thead>
         <tbody class="border-top-0">
            <tr v-for="application in applicationsList.filter(app => app)" :key="application.id">
              <td style="text-align: left;" class="ps-4 fw-semibold text-dark">
                {{ application.drive_title }}
              </td>
              <td class="ps-4 fw-semibold text-dark">
                {{ application.company_name }}
              </td>
              <td class="ps-4 fw-semibold text-dark">
                {{ application.job_title }}
              </td>
              <td>
                <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{'bg-secondary': application.status === 'Pending', 'bg-success': application.status === 'Selected', 'bg-danger': application.status === 'Rejected', 'bg-warning text-dark': application.status === 'Shortlisted'}">
                  {{ application.status }}
                </span>
              </td>
              <td>
                <div class="d-flex gap-2 m-0 flex-wrap">
                <button class="btn btn-primary px-4 rounded-pill" data-bs-toggle="modal" data-bs-target="#applicationModal" @click="openApplicationInfo(application)">
                  Review
                </button>
                <button v-if="application.status=='Pending'" class="btn btn-outline-secondary px-4 rounded-pill"@click="WithdrawApplication(application)">
                  Withdraw
                </button>
                </div>
              </td>
              </tr>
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