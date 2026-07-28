const normaliseId = (value) => String(value ?? '').trim()

const uniqueBy = (items, keyFn) => {
  const seen = new Set()
  return items.filter((item) => {
    const key = keyFn(item)
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
}

export function validateInput(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new Error('The uploaded file must contain a JSON object.')
  }

  const requiredArrays = ['business_outcomes', 'learning_objectives', 'trucs', 'mappings']
  const missing = requiredArrays.filter((key) => !Array.isArray(data[key]))

  if (missing.length) {
    throw new Error(`Missing required array${missing.length > 1 ? 's' : ''}: ${missing.join(', ')}`)
  }

  return data
}

export function analyseMappings(rawData) {
  const data = validateInput(rawData)

  const businessOutcomes = data.business_outcomes.map((bo, index) => ({
    ...bo,
    bo_id: normaliseId(bo.bo_id || bo.id || `BO-${index + 1}`),
    title: bo.title || bo.name || 'Untitled Business Outcome'
  }))

  const learningObjectives = data.learning_objectives.map((lo, index) => ({
    ...lo,
    lo_id: normaliseId(lo.lo_id || lo.id || `LO-${index + 1}`),
    title: lo.title || lo.name || 'Untitled Learning Objective'
  }))

  const trucs = data.trucs.map((truc, index) => ({
    ...truc,
    truc_id: normaliseId(truc.truc_id || truc.id || `TRUC-${index + 1}`),
    title: truc.title || truc.name || 'Untitled TRUC'
  }))

  const boMap = new Map(businessOutcomes.map((bo) => [bo.bo_id, bo]))
  const loMap = new Map(learningObjectives.map((lo) => [lo.lo_id, lo]))
  const trucMap = new Map(trucs.map((truc) => [truc.truc_id, truc]))

  const duplicateKeys = new Map()
  const mappings = data.mappings.map((mapping, index) => {
    const boId = normaliseId(mapping.bo_id)
    const loId = normaliseId(mapping.lo_id)
    const trucId = normaliseId(mapping.truc_id)
    const key = `${boId}|${loId}|${trucId}`
    const count = (duplicateKeys.get(key) || 0) + 1
    duplicateKeys.set(key, count)

    const unknownIds = []
    if (!boId || !boMap.has(boId)) unknownIds.push(boId ? `Unknown BO ID: ${boId}` : 'Missing BO ID')
    if (!loId || !loMap.has(loId)) unknownIds.push(loId ? `Unknown LO ID: ${loId}` : 'Missing LO ID')
    if (trucId && !trucMap.has(trucId)) unknownIds.push(`Unknown TRUC ID: ${trucId}`)

    return {
      ...mapping,
      index,
      bo_id: boId,
      lo_id: loId,
      truc_id: trucId,
      key,
      invalid: unknownIds.length > 0,
      unknownIds
    }
  })

  const duplicateMappingKeys = new Set(
    [...duplicateKeys.entries()].filter(([, count]) => count > 1).map(([key]) => key)
  )

  const rows = businessOutcomes.map((bo) => {
    const allBoMappings = mappings.filter((mapping) => mapping.bo_id === bo.bo_id)
    const invalidMappings = allBoMappings.filter((mapping) => mapping.invalid)
    const validMappings = allBoMappings.filter((mapping) => !mapping.invalid)
    const uniqueValidMappings = uniqueBy(validMappings, (mapping) => mapping.key)
    const duplicateMappings = allBoMappings.filter((mapping) => duplicateMappingKeys.has(mapping.key))

    const loGroups = uniqueBy(
      uniqueValidMappings.map((mapping) => loMap.get(mapping.lo_id)).filter(Boolean),
      (lo) => lo.lo_id
    ).map((lo) => {
      const loMappings = uniqueValidMappings.filter((mapping) => mapping.lo_id === lo.lo_id)
      const linkedTrucs = uniqueBy(
        loMappings.map((mapping) => trucMap.get(mapping.truc_id)).filter(Boolean),
        (truc) => truc.truc_id
      )
      const hasMappingWithoutTruc = loMappings.some((mapping) => !mapping.truc_id)

      return {
        ...lo,
        trucs: linkedTrucs,
        missingTruc: linkedTrucs.length === 0 || hasMappingWithoutTruc
      }
    })

    const linkedLoCount = loGroups.length
    const linkedTrucCount = uniqueBy(
      loGroups.flatMap((lo) => lo.trucs),
      (truc) => truc.truc_id
    ).length
    const losWithoutTrucs = loGroups.filter((lo) => lo.missingTruc)

    let coverageStatus = 'Uncovered'
    if (linkedLoCount > 0 && losWithoutTrucs.length === 0 && linkedTrucCount > 0) {
      coverageStatus = 'Covered'
    } else if (linkedLoCount > 0) {
      coverageStatus = 'Partially Covered'
    }

    const gaps = []
    if (linkedLoCount === 0) gaps.push('No Learning Objective linked')
    if (losWithoutTrucs.length > 0) gaps.push(`${losWithoutTrucs.length} LO${losWithoutTrucs.length > 1 ? 's' : ''} without TRUCs`)
    if (invalidMappings.length > 0) gaps.push(`${invalidMappings.length} invalid mapping${invalidMappings.length > 1 ? 's' : ''}`)
    if (duplicateMappings.length > 0) gaps.push(`${duplicateMappings.length} duplicate mapping row${duplicateMappings.length > 1 ? 's' : ''}`)

    const warnings = [
      ...invalidMappings.flatMap((mapping) => mapping.unknownIds),
      ...(duplicateMappings.length ? ['The same BO–LO–TRUC mapping appears more than once.'] : []),
      ...losWithoutTrucs.map((lo) => `${lo.lo_id} has no valid TRUC.`)
    ]

    const recommendations = []
    if (linkedLoCount === 0) recommendations.push('Link at least one valid Learning Objective to this Business Outcome.')
    if (losWithoutTrucs.length) recommendations.push('Map every linked Learning Objective to at least one valid TRUC.')
    if (invalidMappings.length) recommendations.push('Correct or remove mappings that reference unknown IDs.')
    if (duplicateMappings.length) recommendations.push('Remove repeated mappings so each BO–LO–TRUC relationship is unique.')
    if (!recommendations.length) recommendations.push('No action required. This Business Outcome has complete traceability.')

    return {
      ...bo,
      linkedLoCount,
      linkedTrucCount,
      coverageStatus,
      gaps,
      loGroups,
      invalidMappings,
      duplicateMappings,
      losWithoutTrucs,
      warnings: [...new Set(warnings)],
      recommendations
    }
  })

  const orphanInvalidMappings = mappings.filter((mapping) => !boMap.has(mapping.bo_id))
  const totalInvalidMappings = mappings.filter((mapping) => mapping.invalid).length
  const totalDuplicateMappingRows = mappings.filter((mapping) => duplicateMappingKeys.has(mapping.key)).length

  return {
    projectName: data.project_name || 'BO–LO–TRUC Mapping Review',
    rows,
    orphanInvalidMappings,
    summary: {
      totalBusinessOutcomes: rows.length,
      covered: rows.filter((row) => row.coverageStatus === 'Covered').length,
      partiallyCovered: rows.filter((row) => row.coverageStatus === 'Partially Covered').length,
      uncovered: rows.filter((row) => row.coverageStatus === 'Uncovered').length,
      losWithoutTrucs: rows.reduce((total, row) => total + row.losWithoutTrucs.length, 0),
      invalidMappings: totalInvalidMappings,
      duplicateMappings: totalDuplicateMappingRows
    }
  }
}
