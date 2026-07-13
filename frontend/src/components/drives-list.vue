<script setup>
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { ref } from 'vue';
import { useDriveStore } from '@/stores/auth';
import { useCompanyStore } from '@/stores/auth';

const authStore = useAuthStore();
const router = useRouter();
const driveStore = useDriveStore();
const companyStore = useCompanyStore();

defineProps({
  drives: {
    type: Array,
    required: true,
    default: () => []
  },
});

</script>
<template>
<div class="mt-4 mb-5">
  <h3 class="mb-3" v-if="authStore.userRole === 'admin'">Drives waiting for approval</h3>
  
  <div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th scope="col" class="w-25 ps-4 py-3 text-muted">Title</th>
              <th v-if="authStore.userRole!=='company'" scope="col" class="py-3 text-muted">Company Name</th>
              <th scope="col" class="py-3 text-muted">Start Date</th>
              <th scope="col" class="py-3 text-muted">Deadline</th>
              <th scope="col" class="py-3 text-muted">Position</th>
              <th scope="col" class="py-3 text-muted">Eligibility</th>
              <slot name="status"></slot>
              <th scope="col" class="pe-4 py-3 text-end text-muted">Actions</th>
            </tr>
          </thead>
          <tbody class="border-top-0">
            <template v-if="drives && drives.length > 0">
              <tr v-for="drive in drives" :key="drive.drive_id">
                <td class="ps-4 fw-semibold text-dark">{{ drive.title }}</td>
                <td v-if="authStore.userRole!=='company'" class="text-muted">{{ drive.company_name }}</td>
                <td class="text-muted">{{ drive.start_date }}</td>
                <td class="text-muted">{{ drive.deadline }}</td>
                <td class="text-muted">{{ drive.job_title }}</td>
                <td class="text-muted">{{ drive.eligibility_criteria }}</td>
                <slot name="statusValue" :drive="drive"></slot>
                <td class="pe-4">
                  <div class="d-flex justify-content-end align-items-center gap-2">
                    <slot name="actions" :drive="drive"></slot>
                  </div>
                </td>
              </tr>
            </template>
            
            <tr v-else>
               <td colspan="7" class="text-center text-muted py-5">
                   <i class="bi bi-briefcase fs-4 d-block mb-2"></i>
                   No drives here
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
.capitalize {
  text-transform: capitalize;
}</style>