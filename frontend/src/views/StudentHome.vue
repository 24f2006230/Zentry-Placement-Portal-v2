<script setup>
import {ref , onMounted,computed} from 'vue';
import DrivesList from '@/components/drives-list.vue';
import { useStudentStore , useDriveStore ,useAuthStore } from '@/stores/auth';
import { useRoute , useRouter } from 'vue-router';
import { toast } from 'vue3-toastify';
const studentStore=useStudentStore();
const authStore=useAuthStore();
const activeDrives=ref([]);
const route=useRoute();
const router=useRouter();
const upcomingDrives = ref([]);
const backurlname=['driveinfo']
const dashRoute=['student-home']
const selectedPosition = ref('');

const isProfileComplete = computed(() => {
  const details = studentStore.studentDetails;
  return details && details.skills && details.education && details.experience && details.cv_filename;
});

const loadActiveDrives = async () => {
  const response = await fetch("http://127.0.0.1:5000/drives/active",{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
    }
  })
  if (response.ok) {
    const data = await response.json();
    activeDrives.value = data.drives || [];
  }
};
const loadUpcomingDrives = async () => {
  const response = await fetch("http://127.0.0.1:5000/drives/upcoming",{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
    }
  })
  if (response.ok) {
    const data = await response.json();
    upcomingDrives.value = data.drives || [];
  }
};

const confirmAndApply = (driveId) => {
  const userAgreed = window.confirm("By applying, you agree to share your profile and resume with the company. Do you wish to proceed?");
  
  if (userAgreed) {
    studentStore.applyForDrive(driveId);
  }
};
const filteredDrivesListA = computed(() => {
  if (!selectedPosition.value) {
    return activeDrives.value;
  }
  return  activeDrives.value.filter(drive => drive.job_title === selectedPosition.value);
});
const filteredDrivesListU = computed(() => {
  if (!selectedPosition.value) {
    return upcomingDrives.value;
  }
  return  upcomingDrives.value.filter(drive => drive.job_title === selectedPosition.value);
});

onMounted(async() => {
  await loadActiveDrives();
  await loadUpcomingDrives();
  await studentStore.studentsApplications();
  await studentStore.setStudentDetails(authStore.auth_token);
  await studentStore.reminders();
  try {
    await authStore.fetchPositions();
  } catch (e) {
    console.error("Failed to fetch positions for dropdown", e);
  }
})

</script>
<template>
  <div class="container-fluid min-vh-100 bg-light p-2 p-md-4 w-100 m-0">
    <div v-if="studentStore.studentDetails && !isProfileComplete" class="alert alert-warning alert-dismissible fade show shadow-sm" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>
      <strong>Action Required:</strong> Please complete your profile to apply for job drives.
      <RouterLink v-if="studentStore.studentDetails?.id" :to="{ name: 'student-profile', params: { id: studentStore.studentDetails.id } }" class="alert-link ms-2">Complete Profile Now</RouterLink>
    </div>
    <div class="d-flex justify-content">
    <h2 class="text-start fw-light mt-2 mb-2">
      Welcome, <span class="fw-bold text-seconda" style="font-family: 'Trebuchet MS'">{{ studentStore.studentDetails?.fname }}</span>
    </h2>
    <button
        type="button"
        @click="router.push('/student-dashboard/applications')"
        class="btn ms-auto rounded-pill btn-dark"
      >
        Applications
      </button>
      </div>
    <hr>
    <div v-if="dashRoute.includes($route.name)">
    <div class="container-fluid mb-5">
      <div class="d-flex justify-content-between align-items-end mb-3 ms-1">
  
  <h2 class="fw-semibold text-dark mb-0">Active Drives</h2>
  <div class="w-25">
    <label for="positionFilter" class="form-label fw-bold">Filter Position:</label>
    <select id="positionFilter" class="form-select" v-model="selectedPosition">
      <option value="">All Positions</option>
      <option v-for="pos in authStore.positions" :key="pos.job_title" :value="pos.job_title">
        {{ pos.job_title }}
      </option>
    </select>
  </div>

</div> <DrivesList :drives="filteredDrivesListA">
        <template #actions="{ drive }">
          <div class="d-flex align-items-center gap-2 m-0 flex-wrap">
            <button
              type="button"
              @click="router.push(`/student-dashboard/home/drive/${drive.id}`)"
              class="btn btn-primary rounded-pill"
            >
              Info
            </button>
            <button 
      v-if="studentStore.hasAppliedToDrive(drive.id)" 
      disabled
      class="btn btn-secondary rounded-pill"
      style="min-width: 90px;"
    >
      Applied
    </button>
    
    <button 
      v-else
      @click="confirmAndApply(drive.id)"
      class="btn btn-success rounded-pill"
      style="min-width: 90px;"
    >
      Apply
    </button>
            <span v-if="studentStore.hasAppliedToDrive(drive.id)" class="text-success ms-2" title="Applied">
              <i class="bi bi-check-circle-fill"></i>
            </span>
            <span v-else class="text-muted ms-2" title="Not Applied">
              <i class="bi bi-circle"></i> 
            </span>
          </div>
        </template>
      </DrivesList>
    </div>
<hr>
    <div class="container-fluid mb-4">
  <div class="d-flex justify-content-between align-items-end mb-3 ms-1">
    <h2 class="fw-semibold text-dark mb-0">Upcoming Drives</h2>
    </div>
      <DrivesList :drives="filteredDrivesListU">
        <template #actions="{ drive }">
          <div class="d-flex align-items-center gap-2 m-0 flex-wrap">
            <button
              type="button"
              @click="router.push(`/student-dashboard/home/drive/${drive.id}`)"
              class="btn btn-primary rounded-pill"
            >
              Info
            </button>
            <button v-if="studentStore.reminderActive(drive.id)" disabled class="btn btn-sm btn-outline-secondary rounded-pill "style="min-width: 120px;">
              Reminder Active
            </button>
            <button v-else @click="studentStore.setReminder(drive.id)"class="btn btn-outline-primary rounded-pill "style="min-width: 100px;">
              Set Reminder
            </button>
            <span v-if="studentStore.reminderActive(drive.id)" class="text-success ms-2" title="Reminder Active">
              <i class="bi bi-check-circle-fill"></i>
            </span>
            <span v-else class="text-muted ms-2" title="No Reminder">
              <i class="bi bi-circle"></i> 
            </span>
          </div>
        </template>
      </DrivesList>
    </div>
    </div>
    <div v-if="backurlname.includes($route.name)" class="container-fluid bg-light px-4 pt-3">
  <button @click="$router.back()" class="btn btn-outline-dark mb-3">
    &larr; Back
  </button>
  </div>
   <RouterView v-slot="{ Component, route }">
  <transition name="fade" mode="out-in">
    <component :is="Component" :key="route.path">
      <template #actions="{ drive }">
       <template v-if="drive?.status_of_drive === 'active'">
    <button 
      v-if="studentStore.hasAppliedToDrive(drive.id)" 
      disabled
      class="btn btn-secondary rounded-pill px-3 px-md-5"
    >
      Applied
    </button>
    
    <button 
      v-else
      @click="confirmAndApply(drive.id)"
      class="btn btn-success rounded-pill px-3 px-md-5"
    >
      Apply
    </button>
    
  </template>
<template v-else-if="drive?.status_of_drive === 'upcoming'">
  <button 
  v-if="studentStore.reminderActive(drive.id)" 
  disabled 
  class="btn btn-outline-secondary rounded-pill px-3 px-md-5"
>
  Reminder Active
</button>
 <button 
 v-else
    @click="studentStore.setReminder(drive.id)"
    class="btn btn-outline-primary rounded-pill px-3 px-md-5"
  >Set Reminder
  </button>
</template>
  
  
</template>
    </component>
  </transition>
</RouterView>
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
    .nav-tabs .nav-link {
  color: #495057;
  background: transparent;
  border: 1px solid transparent;
  font-family: 'Trebuchet MS';
}

.nav-tabs .nav-link:hover {
  color: #0d6efd;
  background-color: #f8f9fa;
  border-color: #dee2e6 #dee2e6 transparent;
}

.nav-tabs .nav-link.router-link-active,
.nav-tabs .nav-link.active {
  color: #212529 !important;
  background-color: #ffffff !important;
  border-color: #dee2e6 #dee2e6 #fff !important;
  font-weight: 600;
}
</style>