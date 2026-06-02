<script setup>

defineProps({
  companies: {
    type: Array,
    required: true,
    default: () => []
  }
});
</script>


<template>
<div class="container mt-4">
    <h3 class="mb-3">Companies waiting for approval</h3>
    <div v-if="companies.length > 0" class="table-responsive shadow-sm rounded" style="max-height: 200px; overflow-y: scroll;">
        <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
                <tr>
                    <th scope="col">Company Name</th>
                    <th scope="col">Username</th>
                    <th scope="col">HR Name</th>
                    <th scope="col">Website</th>
                    <th scope="col">Contact</th>
                    <th scope="col">Actions</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="company in companies" :key="company.company_id">
                    <td>{{ company.company_name }}</td>
                    <td>{{ company.username }}</td>
                    <td>{{ company.hr_name }}</td>
                    <td>{{ company.website }}</td>
                    <td>{{ company.contact }}</td>
                    <td>
  <div class="d-flex gap-2 m-0">
    <button 
      type="button"
      @click="$emit('respond-company', { id: company.company_id, action: 'approve',subject:'company' })" 
      class="btn btn-outline-success">
      Approve
    </button>
    <button 
      type="button"
      @click="$emit('respond-company', { id: company.company_id, action: 'reject',subject:'company'})" 
      class="btn btn-outline-danger">
      Reject
    </button>
  </div>
</td>
                </tr>
            </tbody>
        </table>
    </div>
    <div v-else class="alert alert-light text-center mb-0 text-muted" role="alert">
                        <i class="bi bi-buildings fs-4 d-block mb-2"></i>
                        No companies waiting for approval.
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
