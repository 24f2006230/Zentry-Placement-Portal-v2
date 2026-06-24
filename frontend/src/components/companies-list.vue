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
<div class="container mt-4 mb-5">
  <h3 class="mb-3">Companies waiting for approval</h3>
  
  <div class="card border-dark shadow-sm overflow-hidden">
    <div class="card-body p-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th scope="col" class="w-25 ps-4 py-3 text-muted">Company Name</th>
              <th scope="col" class="py-3 text-muted">Username</th>
              <th scope="col" class="py-3 text-muted">HR Name</th>
              <th scope="col" class="py-3 text-muted">Website</th>
              <th scope="col" class="py-3 text-muted">Contact</th>
              <th scope="col" class="pe-4 py-3 text-end text-muted">Actions</th>
            </tr>
          </thead>
          <tbody class="border-top-0">
            <template v-if="companies && companies.length > 0">
              <tr v-for="company in companies" :key="company.company_id">
                <td class="ps-4 fw-semibold text-dark">{{ company.company_name }}</td>
                <td class="text-muted">{{ company.username }}</td>
                <td class="text-muted">{{ company.hr_name }}</td>
                <td class="text-muted">{{ company.website }}</td>
                <td class="text-muted">{{ company.contact }}</td>
                <td class="pe-4">
                  <div class="d-flex justify-content-end align-items-center gap-2 m-0">
                    <button 
                      type="button" 
                      @click="$emit('respond-company', { id: company.company_id, action: 'approve', subject:'company' })" 
                      class="btn btn-outline-success px-3"
                    >
                      Approve
                    </button>
                    <button 
                      type="button" 
                      @click="$emit('respond-company', { id: company.company_id, action: 'reject', subject:'company' })" 
                      class="btn btn-outline-danger px-3"
                    >
                      Reject
                    </button>
                  </div>
                </td>
              </tr>
            </template>
            <tr v-else>
               <td colspan="6" class="text-center text-muted py-5">
                   <i class="bi bi-buildings fs-4 d-block mb-2"></i>
                   No companies waiting for approval.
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
