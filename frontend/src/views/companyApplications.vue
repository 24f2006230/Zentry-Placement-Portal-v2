<script setup>
import { useRouter ,useRoute } from 'vue-router';
import { useAuthStore , useCompanyStore,useApplicatonStore ,useDriveStore } from '@/stores/auth';
import { onMounted , ref ,computed } from 'vue';
import { toast } from 'vue3-toastify';

const route=useRoute();
const router=useRouter();
const companyStore=useCompanyStore();
const authStore=useAuthStore();
const applicationsStore=useApplicatonStore();
const driveStore=useDriveStore();
const applicationsList= ref([])
const selectedApplication= ref(null);
const newStatus = ref('');
const feedback=ref('');
const completingApplicationId = ref(null);
const interviewFeedback = ref('');
const isLoading = ref(false);

onMounted(async () => {
    const data = await companyStore.loadApplicationsOfDrive(route.params.drive_id);
    applicationsList.value = data || [];
    await applicationsStore.loadscheduledInterviews();
    driveStore.loadDrive(route.params.drive_id)
});

const triggerExport = async () => {
  if (!companyStore.companyDetails?.company?.id) {
    console.error("Cannot export: Company ID is missing from the store.");
    return;
  }

  isLoading.value = true;
  
  try {
    const response = await fetch(`http://127.0.0.1:5000/export/csv/drive/${route.params.drive_id}`, {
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
    companyStore.fetchNotifications();
  }
};

const openApplicationInfo = async (application) => {
  selectedApplication.value = application;
  newStatus.value = application.status;
  feedback.value = '';
};
const openInterviewplanner = async (application) => {
  selectedApplication.value = application;
};

const interviewData = ref({
  round_name: '',
  date: '',
  meeting_link: '',
  feedback:''
})
const getActiveInterview = (applicationId) => {
  if (!applicationsStore.scheduledInterviews) return null;
  const appInterviews = applicationsStore.scheduledInterviews.filter(
    (inv) => inv.application_id === applicationId
  );
  
  if (appInterviews.length === 0) return null;
  const activeScheduled = appInterviews.find(inv => inv.status === 'Scheduled');
  if (activeScheduled) return activeScheduled;
  appInterviews.sort((a, b) => new Date(b.date) - new Date(a.date));
  return appInterviews[0]; 
};

const isInterviewScheduled = (applicationId) => {
  const active = getActiveInterview(applicationId);
  return active !== null && active.status === 'Scheduled';
};

const isInterviewCompleted = (applicationId) => {
  const active = getActiveInterview(applicationId);
  return active !== null && active.status === 'Completed';
};

const getInterviewDate = (applicationId) => {
  const active = getActiveInterview(applicationId);
  if (active && active.date) {
    const dateObj = new Date(active.date);
    return dateObj.toLocaleString('en-US', { 
        month: 'short', 
        day: 'numeric', 
        hour: 'numeric', 
        minute: '2-digit' 
    });
  }
  return '';
};
const getScheduleButtonText = (applicationId) => {

  if (isInterviewScheduled(applicationId)) {
      return 'Interview Scheduled'; 
  }
  if (isInterviewCompleted(applicationId)) {
      return ' Schedule Next Round';
  }
  return 'Schedule Interview';
};

const openCompleteModal = (applicationId) => {
    completingApplicationId.value = applicationId;
    interviewFeedback.value = '';
};


const markAsCompleted = async () => {
    if (!completingApplicationId.value) return;

    try {
        const response = await fetch(`http://127.0.0.1:5000/interview/complete`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authStore.auth_token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                application_id: completingApplicationId.value,
                feedback: interviewFeedback.value
            })
        });

        if (response.ok) {
            toast.success("Interview marked as completed!");
            await applicationsStore.loadscheduledInterviews();
            const closeBtn = document.querySelector('#completeInterviewModal .btn-close');
            if (closeBtn) closeBtn.click();
        } else {
            toast.error("Failed to mark interview as completed.");
        }
    } catch (error) {
        toast.error("An error occurred.");
    }
};
const selectedOL = ref(null);
const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedOL.value = file;
  }
};

const submitSchedule = async () => {
  authStore.startLoading();
try {
  
    const response = await fetch('http://127.0.0.1:5000/interview/schedule', {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({
        application_id: selectedApplication.value.id,
        round_name: interviewData.value.round_name,
        date: interviewData.value.date,
        meeting_link: interviewData.value.meeting_link,
        note:interviewData.value.note
      })
    });
    const result = await response.json()
    if (response.ok) {
    toast.success(result.message);
    interviewData.value = {
      round_name: '',
      date: '',
      meeting_link: '',
      note:''
    };
    await applicationsStore.loadscheduledInterviews();
    const closeBtn = document.querySelector('#scheduleInterviewModal .btn-close');
    if (closeBtn) closeBtn.click();
  }else{
    toast.error(result.message)
  }
} catch (error) {
    toast.error(error);
  }
  authStore.stopLoading();
};
const updateStatus = async () => {
  if (!selectedApplication.value || !newStatus.value) return;

  const formData = new FormData();
  formData.append('status', newStatus.value);
  formData.append('feedback', selectedApplication.value.feedback);
  if (selectedOL.value) {
    formData.append('ol', selectedOL.value);
  }

  try {
    const response = await fetch(`http://127.0.0.1:5000/applications/${selectedApplication.value.id}/status`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: formData 
    });

    if (response.ok) {
      toast.success("Application status updated successfully");
      const data = await companyStore.loadApplicationsOfDrive(route.params.drive_id);
      applicationsList.value = data || [];
    await applicationsStore.loadscheduledInterviews();
    } else {
      toast.error("Failed to update status");
    }
  } catch (error) {
    console.error("Error updating status:", error);
  }
};

const confirmAndMarkPlaced = async () => {
  const isConfirmed = window.confirm("Are you sure you want to mark this candidate as Placed? This will finalize their application.");
  if (isConfirmed) {
    newStatus.value = 'Selected'; 
    await updateStatus(); 
    const closeBtn = document.querySelector('#applicationModal .btn-close');
    if (closeBtn) closeBtn.click();
    window.location.reload();
  }
};
const confirmAndMarkRejected = async () => {
    const isConfirmed = window.confirm("Are you sure you want to mark this candidate as Rejected? This will finalize their application.");
    if (isConfirmed) {
        newStatus.value = 'Rejected';
        await updateStatus();
        const closeBtn = document.querySelector('#applicationModal .btn-close');
        if (closeBtn) closeBtn.click();
        window.location.reload();
    }
};

const getInterviewHistory = (applicationId) => {
    if (!applicationsStore.scheduledInterviews) return [];
    return applicationsStore.scheduledInterviews
        .filter(inv => inv.application_id === applicationId)
        .sort((a, b) => new Date(a.date) - new Date(b.date));
        
};
const dateError = computed(() => {
  {if (!interviewData.value.date) return null;
  const date = new Date(interviewData.value.date)
  const now = new Date()
  now.setHours(0, 0, 0, 0)

  if (date < now) {
    return "Interview date cannot be in the past."
  }
  return null
}})
</script>
<template>
    <div class="container mt-4 mb-5">
   <div class="modal fade" id="applicationModal" tabindex="-1" aria-labelledby="applicationModalLabel" aria-hidden="true">
  <div class="modal-dialog modal-lg modal-dialog-centered">
    <div class="modal-content border-0 shadow">
      
      <div class="modal-header bg-light border-bottom-0">
        <h5 class="modal-title fw-bold" id="applicationModalLabel">Review Application</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close" @click="$event.target.blur()"></button>
      </div>

      <div class="modal-body p-4 p-md-5" v-if="selectedApplication">
        
        <h5 class="fw-semibold mb-4">Student Information</h5>
        <div class="row g-3 mb-5">
          <div class="col-12">
            <label class="form-label fw-bold small text-dark mb-1">Student Name</label>
            <input type="text" class="form-control bg-light" :value="selectedApplication.student_fname + ' ' + selectedApplication.student_lname" readonly>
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
            <a :href="`http://127.0.0.1:5000/static/uploads/cv/${selectedApplication.cv_filename}`" target="_blank" class="btn btn-outline-secondary w-100" :class="{'disabled': !selectedApplication.cv_filename}">
              View Resume
            </a>
          </div>
      <div v-if="!['Selected', 'Rejected'].includes(selectedApplication.status) && selectedApplication.status_of_drive !== 'closed'" class="col-12">
    <label class="form-label fw-bold small text-dark mb-1">Feedback</label>
    <textarea class="form-control bg-light" v-model="selectedApplication.feedback" rows="3" placeholder="Enter feedback for the student (optional)..."></textarea>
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
            <div v-if="interview.feedback" class="mt-2 small border-top pt-2">
                <strong>Feedback:</strong> {{ interview.feedback }}
            </div>
        </li>
    </ul>
</div>
<div v-if="['Shortlisted'].includes(selectedApplication.status) && selectedApplication.status_of_drive !== 'closed'" class="form-group mb-3">
        <label for="olUpload" class="form-label text-muted small fw-medium mb-1">Upload Offer Letter (PDF, DOCX)</label>
        <input type="file" id="olUpload" class="form-control" @change="handleFileChange" accept=".pdf,.doc,.docx">
</div>
<div v-if="selectedApplication.ol_filename" class="col-md-6 d-flex align-items-end">
<a :href="`http://127.0.0.1:5000/static/uploads/offerletter/${selectedApplication.ol_filename}`" target="_blank" class="btn btn-outline-secondary w-100" :class="{'disabled': !selectedApplication.cv_filename}">
              View Offer Letter
            </a>
            </div>
<div v-if="!['Selected', 'Rejected'].includes(selectedApplication.status) && selectedApplication.status_of_drive !== 'closed'" class="col-12 mt-4">
    <label class="form-label fw-bold small text-dark mb-2">Update Status</label>
    <div class="d-flex flex-wrap align-items-center gap-3">
        <div class="d-flex gap-2 flex-grow-1" style="min-width: 250px;">
            <select class="form-select flex-grow-1" v-model="newStatus">
                <option value="Pending">Pending</option>
                <option value="Shortlisted">Shortlisted</option>
            </select>
            <button type="button" class="btn btn-dark px-4" @click="updateStatus" data-bs-dismiss="modal">
                Update
            </button>
        </div>
        <div class="d-flex gap-2 ms-auto">
            <button type="button" class="btn btn-danger px-3 shadow-sm" @click="confirmAndMarkRejected">
                <i class="bi bi-x-circle-fill me-1"></i> Reject
            </button>
            <button type="button" class="btn btn-success px-3 text-nowrap shadow-sm" @click="confirmAndMarkPlaced">
                <i class="bi bi-check-circle-fill me-1"></i> Mark as Placed
            </button>
        </div>
    </div>
</div>


        </div>
      </div>
    </div>
  </div>
</div>
<div class="d-flex justify-content">
<h2>Drive : {{driveStore.drive.title }}</h2><button v-if="authStore.userRole === 'company'"
    @click="triggerExport" 
    :disabled="isLoading || !companyStore.companyDetails?.company?.id"
    class="btn rounded-pill ms-auto btn-dark"
  >
    {{ isLoading ? 'Starting Export...' : 'Export Applications to CSV' }}
  </button></div>
  <br>
  <br>
<div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table style="text-align: center;" class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th style="text-align: left;" scope="col" class="w-25 ps-4 py-3 text-muted">Student Name</th>
              <th scope="col" class="py-3 text-muted">Status</th>
              <th scope="col" class="py-3 text-muted text-end pe-5">Actions</th>
            </tr>
          </thead>
         <tbody class="border-top-0">
            <tr v-for="application in applicationsList.filter(app => app)" :key="application.id">
              <td style="text-align: left;" class="ps-4 fw-semibold text-dark">
                {{ application.student_fname }} {{ application.student_lname }}
              </td>
              <td>
                <span class="badge rounded-pill px-3 py-2 text-capitalize"
                      :class="{'bg-secondary': application.status === 'Pending', 'bg-success': application.status === 'Selected', 'bg-danger': application.status === 'Rejected', 'bg-warning text-dark': application.status === 'Shortlisted'}">
                  {{ application.status }}
                </span>
              </td>
               <td>
              <div class="d-flex justify-content-end pe-4 gap-2 m-0 flex-wrap">

  <p v-if="isInterviewCompleted(application.id)" class="m-0 align-self-center pe-3 text-success" style="font-weight: 600; font-size: 0.875rem;">
    <i class="bi bi-check-circle-fill me-1"></i> Interview Completed
  </p>
  <p v-else-if="isInterviewScheduled(application.id) && application.status === 'Shortlisted'" class="m-0 align-self-center pe-3" style="color: #dc3545; font-weight: 600; font-size: 0.875rem;">
    Scheduled: {{ getInterviewDate(application.id) }}
  </p>

  <button 
    v-if="application.status === 'Shortlisted' && isInterviewScheduled(application.id) && !isInterviewCompleted(application.id)" 
    class="btn btn-outline-success px-3 rounded-pill" 
    data-bs-toggle="modal" 
    data-bs-target="#completeInterviewModal" 
    @click="openCompleteModal(application.id)">
    Mark Completed
</button>
  <button 
    v-if="application.status === 'Shortlisted' && application.status_of_drive !== 'closed'" 
    :disabled="isInterviewScheduled(application.id)"
    class="btn btn-dark px-4 rounded-pill" 
    data-bs-toggle="modal" 
    data-bs-target="#scheduleInterviewModal" 
    @click="openInterviewplanner(application)"
>
  {{ getScheduleButtonText(application.id) }}
</button>

  <button class="btn btn-primary px-4 rounded-pill" data-bs-toggle="modal" data-bs-target="#applicationModal" @click="openApplicationInfo(application)">
    Review
  </button>

</div>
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
  <div class="modal fade" id="completeInterviewModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow">
            <div class="modal-header bg-light border-bottom-0">
                <h5 class="modal-title fw-bold">Complete Interview</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"@click="$event.target.blur()"></button>
            </div>
            <div class="modal-body p-4">
                <label class="form-label fw-bold small text-dark mb-2">Interview Feedback</label>
                <textarea 
                    class="form-control bg-light" 
                    v-model="interviewFeedback" 
                    rows="4" 
                    placeholder="Enter feedback for this interview round...">
                </textarea>
            </div>
            <div class="modal-footer border-top-0">
                <button type="button" class="btn btn-light" data-bs-dismiss="modal"@click="$event.target.blur()">Cancel</button>
                <button type="button" class="btn btn-success px-4" data-bs-dismiss="modal" @click="markAsCompleted">
                    Submit & Complete
                </button>
            </div>
        </div>
    </div>
</div>
  <div class="modal fade" id="scheduleInterviewModal" tabindex="-1" aria-labelledby="scheduleInterviewModalLabel" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        
        <div class="modal-header">
          <h5 class="modal-title" id="scheduleInterviewModalLabel">Schedule Interview</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close" @click="$event.target.blur()"></button>
        </div>
        
        <div class="modal-body">
          <form @submit.prevent="submitSchedule" id="scheduleForm">
            
            <div class="mb-3">
              <label for="roundName" class="form-label">Round Name</label>
              <input 
                type="text" 
                class="form-control" 
                id="roundName" 
                v-model="interviewData.round_name" 
                placeholder="e.g., Technical Round 1" 
                required
              >
            </div>
            
            <div class="mb-3">
              <label for="interviewDate" class="form-label">Interview Date</label>
              <input 
                type="datetime-local" 
                class="form-control" 
                id="interviewDate" 
                v-model="interviewData.date" 
                required><p v-if="dateError" style="color: red; font-weight: bold;">{{ dateError }}</p>
            </div>
            
            <div class="mb-3">
              <label for="meetingLink" class="form-label">Meeting Link (Optional)</label>
              <input 
                type="url" 
                class="form-control" 
                id="meetingLink" 
                v-model="interviewData.meeting_link" 
                placeholder="https://meet.google.com/..."
              >
            </div>
            <div class="mb-3">
              <label for="meetingLink" class="form-label">Note (Optional)</label>
              <input 
                type="text" 
                class="form-control" 
                id="note" 
                v-model="interviewData.note"
              >
            </div>

          </form>
        </div>
        
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal"@click="$event.target.blur()">Cancel</button>
          <button :class="{disabled:dateError}" type="submit" form="scheduleForm" data-bs-dismiss="modal" class="btn btn-dark">Confirm Schedule</button>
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