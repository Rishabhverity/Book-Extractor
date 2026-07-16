import Papa from "papaparse"
import * as XLSX from "xlsx"

export function parseFile(file) {
  const extension = file.name.split(".").pop().toLowerCase()

  if (extension === "json") {
    return parseJson(file)
  }

  if (extension === "csv") {
    return parseCsv(file)
  }

  if (extension === "xlsx" || extension === "xls") {
    return parseExcel(file)
  }

  return Promise.reject(
    new Error("Unsupported file format. Use JSON, CSV, XLSX, or XLS.")
  )
}

function parseJson(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()

    reader.onload = (event) => {
      try {
        resolve(JSON.parse(event.target.result))
      } catch {
        reject(new Error("The selected file contains invalid JSON."))
      }
    }

    reader.onerror = () => {
      reject(new Error("The file could not be read."))
    }

    reader.readAsText(file)
  })
}

function parseCsv(file) {
  return new Promise((resolve, reject) => {
    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,

      complete: (result) => {
        if (result.errors.length > 0) {
          reject(new Error("The selected CSV file is invalid."))
          return
        }

        resolve({
          book_title: file.name,
          learning_units: result.data,
        })
      },

      error: () => {
        reject(new Error("The CSV file could not be read."))
      },
    })
  })
}

function parseExcel(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()

    reader.onload = (event) => {
      try {
        const workbook = XLSX.read(event.target.result, {
          type: "array",
        })

        const firstSheetName = workbook.SheetNames[0]
        const worksheet = workbook.Sheets[firstSheetName]

        const rows = XLSX.utils.sheet_to_json(worksheet)

        resolve({
          book_title: file.name,
          learning_units: rows,
        })
      } catch {
        reject(new Error("The Excel file could not be parsed."))
      }
    }

    reader.onerror = () => {
      reject(new Error("The Excel file could not be read."))
    }

    reader.readAsArrayBuffer(file)
  })
}