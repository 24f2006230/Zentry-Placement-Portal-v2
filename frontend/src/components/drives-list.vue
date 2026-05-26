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
<div class="container mt-5 mb-5">
    <div v-if="drives.length > 0" class="table-responsive shadow-sm rounded" style="max-height: 200px; overflow-y: scroll;">
        <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
                <tr>
                    <th scope="col">Title</th>
                    <th scope="col">Company Name</th>
                    <th scope="col">Date created</th>
                    <th scope="col">Deadline</th>
                    <th scope="col">Position</th>
                    <th scope="col">Eligibility</th>
                    <th scope="col">Status</th>
                    <th scope="col">Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="drive in drives" :key="drive.drive_id">
                    <td>{{ drive.drive_title }}</td>
                    <td>{{ drive.company_name }}</td>
                    <td>{{ drive.drive_date }}</td>
                    <td>{{ drive.drive_deadline }}</td>
                    <td>{{ drive.position.title }}</td>
                    <td>{{ drive.eligibility_criteria }}</td>
                    <td><span class="badge bg-secondary">{{ drive.status_of_drive }}</span></td>
                    <td><slot name="actions" :drive="drive"></slot>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
    <div v-else class="alert alert-light text-center mb-0 text-muted" role="alert">
                        <i class="bi bi-briefcase fs-4 d-block mb-2"></i>
                        No drives here
                    </div>
</div>
</template>