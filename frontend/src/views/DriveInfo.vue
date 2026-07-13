<script setup>
import { onMounted , ref } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';


const title = ref('');
const start_date = ref('');
const deadline = ref('');
const eligibility_criteria = ref('');
const description = ref('');
const experience = ref('');
const skills = ref('');
const job_title = ref('');
const job_description = ref('');
const salary_range = ref('');
const status_of_drive = ref('');

const route=useRoute();
const authStore=useAuthStore();

onMounted (async () => {
  console.log('DriveInfo component mounted with route params:', route.params);
  const driveId=route.params.id;
  
try {
      const response = await fetch(`http://127.0.0.1:5000/drive/${driveId}`, {
        headers: {
          'Authorization': `Bearer ${authStore.auth_token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        const drive = data.drive;
        
        title.value = drive.title;
        start_date.value = drive.start_date;
        deadline.value = drive.deadline;
        eligibility_criteria.value = drive.eligibility_criteria;
        description.value = drive.description;
        experience.value = drive.experience;
        skills.value = drive.skills;
        job_title.value = drive.job_title;
        job_description.value = drive.job_description;
        salary_range.value = drive.salary_range;
        status_of_drive.value = drive.status_of_drive;
      }
    } catch (e) {
      console.error(e);
    }})
</script>

<template>
  <div class="container mt-4 mb-5">
    <h2 class="mb-3"> Drive Info :</h2>
    <div class="card p-5 shadow-sm">
      <div class="d-flex justify-content-between align-items-center mb-4">
  
  <div class="d-flex align-items-center gap-3">
    <h2 class="mb-0">{{ title }}</h2>
    <span class="badge rounded-pill px-4 py-2 text-capitalize"
          :class="{'bg-success': status_of_drive === 'active', 'bg-primary': status_of_drive === 'upcoming', 'bg-secondary': status_of_drive === 'closed'}">
      {{ status_of_drive }}
    </span>
  </div>

  <slot name="actions" :drive="{ id: route.params.id, status_of_drive: status_of_drive }"></slot>
  
</div>
      <hr>
      <div class="row g-3">
        <div class="col-md-6"><p><strong>Job Title:</strong> {{ job_title }}</p></div>
        <div class="col-md-6"><p><strong>Salary Range:</strong> {{ salary_range }}</p></div>
        <div class="col-md-6"><p><strong>Start Date:</strong> {{ start_date }}</p></div>
        <div class="col-md-6"><p><strong>Deadline:</strong> {{ deadline }}</p></div>
        <div class="col-md-6"><p><strong>Experience Required:</strong> {{ experience }}</p></div>
        <div class="col-md-6"><p><strong>Skills:</strong> {{ skills }}</p></div>
        <div class="col-12"><p><strong>Eligibility Criteria:</strong> {{ eligibility_criteria }}</p></div>
        <div class="col-12"><p><strong>Job Description:</strong> {{ job_description }}</p></div>
        <div class="col-12"><p><strong>Drive Description:</strong> {{ description }}</p></div>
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