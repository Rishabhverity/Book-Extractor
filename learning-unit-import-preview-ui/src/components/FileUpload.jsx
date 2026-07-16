function FileUpload({onFileSelect}){
    function handleFileChange(event){
        const selectedFile=event.target.files[0]

        if (!selectedFile){
            return
        }
        onFileSelect(selectedFile)
    }
    return(
        <section>
            <h2>Upload Learning Units</h2>
            <p>Choose from CSV, Excel or JSON to preview</p>
            <input
                type="file"
                accept=".json,.xls,.xlsx,.csv"
                onChange={handleFileChange}

            />
        </section>
    )
}
export default FileUpload