<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/store.js';
import { toast } from 'vue3-toastify'

const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();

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
const new_job_title = ref('');

const driveId = computed(() => route.params.id);
const isEdit = computed(() => !!driveId.value);

onMounted(async () => {
  await authStore.fetchPositions();

  if (isEdit.value) {
    try {
      const response = await fetch(`http://127.0.0.1:5000/drive/${driveId.value}`, {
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
      }
      else if(response.status=404){
        return
      }
    } catch (e) {
      console.error(e);
    }
  }
});

const dateError = computed(() => {
  if (!isEdit.value)
  {if (!start_date.value || !deadline.value) return null

  const start = new Date(start_date.value)
  const end = new Date(deadline.value)
  
  const now = new Date()
  now.setHours(0, 0, 0, 0)

  if (start < now) {
    return "Start date cannot be in the past."
  }
  if (end <= start) {
    return "Deadline must be strictly after the start date."
  }

  return null
}if(isEdit.value){
  if (!start_date.value || !deadline.value) return null

  const start = new Date(start_date.value)
  const end = new Date(deadline.value)
  
  const now = new Date()
  now.setHours(0, 0, 0, 0)
  if (end <= start) {
    return "Deadline must be strictly after the start date."
  }

  return null
}})

const textErrors = computed(() => {
  const hasJobTitle = job_title.value && job_title.value.toString().trim().length > 0;
  const hasNewJobTitle = new_job_title.value && new_job_title.value.trim().length > 0;

  if (!hasJobTitle && !hasNewJobTitle) {
    return "Please select a Job Position or enter a new one.";
  }

  if (!hasJobTitle && hasNewJobTitle && new_job_title.value.trim().length < 3) {
    return "New Job Position must be at least 3 characters long.";
  }

  if (title.value.trim().length === 0) {
    return "Drive Title is required.";
  }

  if (title.value.trim().length < 3) {
    return "Drive Title must be at least 3 characters long.";
  }

  if (hasNewJobTitle && job_description.value.trim().length < 10) {
    return "Job description must be at least 10 characters.";
  }

  return null;
})

async function submitForm() {
  if (dateError.value) {
    alert("Please fix the date errors before submitting!")
    return
  }
  const final_job_title = job_title.value ? job_title.value : new_job_title.value;
  
  const url = isEdit.value 
    ? `http://127.0.0.1:5000/drive/${driveId.value}/update`
    : 'http://127.0.0.1:5000/drive/create-drive';
    
  const method = isEdit.value ? 'PUT' : 'POST';
  authStore.startLoading();
  try {
    const response = await fetch(url, {
      method: method,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({
        "title": title.value,
        "job_title": final_job_title,
        "job_description": job_description.value,
        "description": description.value,
        "start_date": start_date.value,
        "deadline": deadline.value,
        "skills": skills.value,
        "experience": experience.value,
        "eligibility_criteria": eligibility_criteria.value,
        "salary": salary_range.value
      })
    });

    if (response.ok) {
      toast.success(isEdit.value ? "Drive updated successfully!" : "Drive created successfully!");
      if (!isEdit.value) {
        resetForm();
      } else {
        router.push('/company-dashboard/active');
      }
    } else {
      const err = await response.json();
      toast.error(`Error: ${err.message}`);
    }
  } catch (e) {
    console.error(e);
    toast.error(`Failed: ${e.message}`);
  }
  authStore.stopLoading()
}
  
  

async function deleteDrive() {
  if (!confirm("Are you absolutely sure you want to permanently delete this recruitment drive?")) return;
  authStore.startLoading()

  try {
    const response = await fetch(`http://127.0.0.1:5000/drive/${driveId.value}/delete`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success("Drive deleted successfully.");
      router.push('/company-dashboard/active');
    } else {
      toast.error("Failed to delete drive entry.");
    }
  } catch (e) {
    console.error(e);
  }
  authStore.stopLoading()
}
async function closeDrive() {
  if (!confirm("Are you absolutely sure you want to close this recruitment drive? (This action cannot be undone)")) return;
  authStore.startLoading()
  const final_job_title = job_title.value ? job_title.value : new_job_title.value;
  try {
    const response = await fetch(`http://127.0.0.1:5000/drive/${driveId.value}/update`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({
        "job_title": final_job_title,
        "job_description": job_description.value,
        "status_of_drive": "closed"
      })
    });

    if (response.ok) {
      toast.success("Drive closed successfully.");
      router.push('/company-dashboard/active');
    } else {
      toast.error("Failed to close drive entry.");
    }
  } catch (e) {
    console.error(e);
  }
  authStore.stopLoading()
}

function resetForm() {
  title.value = '';
  start_date.value = '';
  deadline.value = '';
  eligibility_criteria.value = '';
  description.value = '';
  experience.value = '';
  skills.value = '';
  job_title.value = '';
  job_description.value = '';
  salary_range.value = '';
  new_job_title.value = '';
}


</script>

<template>
  <div class="min-vh-100 bg-light p-2 p-md-4 m-0">
    <h2 v-if="!isEdit" class="mb-4">Create Drive</h2>
    <h2 v-if="isEdit" class="mb-4">Edit Drive</h2>

    <div class="row g-4">
      <div class="col-12">
        <label for="drivetitle" class="form-label fw-bold">Drive Title</label>
        <input 
          type="text" 
          class="form-control" 
          v-model="title" 
          placeholder="Title" 
          required
        >
      </div>

      <div class="col-12 col-md-6">
        <label for="position" class="form-label fw-bold">Job Title</label>
        <select class="form-control" v-model="job_title">
          <option value="">-- Clear selection / Create New --</option>
          <option 
            v-for="job_position in authStore.positions" 
            :key="job_position.id" 
            :value="job_position.job_title"
          >
            {{ job_position.job_title }}
          </option>
        </select>
      </div>

      <div class="col-12 col-md-6">
        <label for="customposition" class="form-label fw-bold">Or enter new Job Title</label>
        <input 
          type="text" 
          class="form-control mb-3" 
          placeholder="New Job Title"
          v-model="new_job_title"
          :disabled="job_title !== ''" 
        >

        <label for="job_description" class="form-label fw-bold">Job Description</label>
        <input 
          type="text" 
          class="form-control" 
          v-model="job_description"
          :disabled="job_title !== ''" 
          placeholder="Job Description"
        >
      </div>

      <div class="col-12 col-md-6">
        <label for="drivedate" class="form-label fw-bold">Start Date</label>
        <input type="date" class="form-control" v-model="start_date" :disabled="isEdit">
      </div>
      <div class="col-12 col-md-6">
        <label for="drivedeadline" class="form-label fw-bold">Deadline</label>
        <input type="date" class="form-control" v-model="deadline">
      </div>
      <p v-if="dateError && !isEdit.value" style="color: red; font-weight: bold;">
      {{ dateError }}
    </p>

      <div class="col-12 col-md-6">
        <label for="eligibility_criteria" class="form-label fw-bold">Eligibility Criteria</label>
        <input type="text" class="form-control" v-model="eligibility_criteria" placeholder="Eligibility Criteria">
      </div>

      <div class="col-12 col-md-6">
        <label for="drive_description" class="form-label fw-bold">Drive Description</label>
        <input type="text" class="form-control" v-model="description" placeholder="Drive Description">
      </div>

      <div class="col-12 col-md-6">
        <label for="skills" class="form-label fw-bold">Skills</label>
        <input type="text" class="form-control" v-model="skills" placeholder="Skills">
      </div>

      <div class="col-12 col-md-6">
        <label for="experience" class="form-label fw-bold">Experience</label>
        <input type="text" class="form-control" v-model="experience" placeholder="Experience">
      </div>

      <div class="col-12 col-md-6">
        <label for="salary_range" class="form-label fw-bold">Salary Range</label>
        <input type="text" class="form-control" v-model="salary_range" placeholder="Salary Range">
      </div>
  <p v-if="textErrors" style="color: red; font-weight: bold;">
      {{ textErrors }}
    </p>
      <div class="col-12 mt-4 d-flex gap-3">
        <button 
          type="button" 
          @click="submitForm" 
          class="btn btn-dark btn-lg px-4" v-if="isEdit" :disabled="!!textErrors"
        >Save Changes</button>
        <button 
          type="button" 
          @click="submitForm" 
          class="btn btn-dark btn-lg px-4" v-if="!isEdit" :disabled="!!dateError || !!textErrors"
        >Create Drive
        </button>

        <button 
          v-if="isEdit" 
          type="button" 
          @click="deleteDrive" 
          class="btn btn-danger btn-lg px-4"
        >
          Delete Drive
        </button>
        <button 
          v-if="isEdit" 
          type="button" 
          @click="closeDrive" 
          class="btn btn-secondary btn-lg px-4"
        >
          Close Drive
        </button>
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