"""Compile the production mesh and UI callbacks against the host test radio and serial port."""

def write_callbacks(repo):
    mesh = repo / "examples/companion_radio/MyMesh.cpp"
    ui = repo / "src/helpers/ui/companion-new/UITask.cpp"
    methods = []
    for source, signature in [(mesh, "void MyMesh::onControlDataRecv("),
                              (mesh, "void MyMesh::cancelPocketRequest("),
                              (mesh, "void MyMesh::logTx("),
                              (mesh, "void MyMesh::logTxFail("),
                              (ui, "static long screenTimeoutMillis("),
                              (ui, "void UITask::onPocketTxDone("),
                              (ui, "void UITask::onControlDataRecv("),
                              (ui, "void UITask::begin("),
                              (ui, "void UITask::loop("),
                              (ui, "void UITask::setCurrScreen("),
                              (ui, "char UITask::checkDisplayOn("),
                              (ui, "char UITask::handleLongPress(")]:
        text = source.read_text()
        start = text.index(signature)
        # Each production method ends with an unindented closing brace.
        methods.append(text[start:text.index("\n}", start) + 2])
    (repo / "t1-test-callbacks.h").write_text("\n".join(methods))
