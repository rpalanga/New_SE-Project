<script setup>
// "Come lavoriamo": dalla location al montaggio, con il progetto in AutoCAD.
// Usato nella Home e in Chi siamo. Testi e riquadro stanno qui: la pagina decide solo la posizione.
const { t } = useI18n()

// computed: i testi si ricalcolano quando cambia la lingua
const steps = computed(() =>
    ['area', 'measurements', 'project', 'setup'].map((id) => ({
        title: t(`howWeWork.steps.${id}.title`),
        text: t(`howWeWork.steps.${id}.text`),
    })),
)
</script>

<template>
    <section class="bg-sabbia py-16">
        <div class="mx-auto max-w-6xl px-4">
            <NumberedPoints :title="$t('howWeWork.title')" :text="$t('howWeWork.text')" :points="steps" />
        </div>
    </section>
</template>