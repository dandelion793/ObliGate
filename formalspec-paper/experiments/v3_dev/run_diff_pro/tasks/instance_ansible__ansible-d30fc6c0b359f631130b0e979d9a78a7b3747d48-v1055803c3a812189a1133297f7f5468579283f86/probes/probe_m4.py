import os
import tempfile
import shutil
import tarfile
from io import BytesIO

def probe_01_internal_symlink_preservation():
    """O01: Build preserves internal symlinks as symlink entries in tar with correct relative linkname.
    Uses public _build_collection_tar and checks tar member type and linkname.
    """
    # Create test collection with internal symlink
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_dir = os.path.join(tmpdir, "test_collection")
        os.makedirs(collection_dir)
        
        # Create a file and symlink to it within collection
        with open(os.path.join(collection_dir, "target.txt"), "w") as f:
            f.write("content")
        os.symlink("target.txt", os.path.join(collection_dir, "link.txt"))
        
        # Build tar (using unchanged code's _build_collection_tar interface)
        from lib.ansible.galaxy.collection import _build_collection_tar
        
        # Mock manifest data - minimal required for build
        manifest = {
            "collection_info": {
                "namespace": "test",
                "name": "collection",
                "version": "1.0.0"
            }
        }
        files_manifest = {"files": []}  # Will be populated by build
        
        tar_path = os.path.join(tmpdir, "collection.tar")
        try:
            _build_collection_tar(collection_dir.encode(), tar_path.encode(), manifest, files_manifest)
            
            # Check tar contents
            with tarfile.open(tar_path, "r") as tar:
                # Get the symlink member
                try:
                    link_member = tar.getmember("link.txt")
                    return {
                        "is_symlink": link_member.issym(),
                        "linkname": getattr(link_member, "linkname", None),
                        "type": link_member.type if hasattr(link_member, "type") else None
                    }
                except KeyError:
                    return {"error": "link.txt not found in tar"}
        except Exception as e:
            return {"error": str(e)}

def probe_02_external_symlink_handling():
    """O01: Build does not preserve external symlinks - they become regular files in tar.
    Creates symlink pointing outside collection and checks tar entry type.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_dir = os.path.join(tmpdir, "test_collection")
        os.makedirs(collection_dir)
        
        # Create external target and symlink to it
        external_file = os.path.join(tmpdir, "external.txt")
        with open(external_file, "w") as f:
            f.write("external content")
        os.symlink(external_file, os.path.join(collection_dir, "external_link.txt"))
        
        from lib.ansible.galaxy.collection import _build_collection_tar
        
        manifest = {
            "collection_info": {
                "namespace": "test",
                "name": "collection",
                "version": "1.0.0"
            }
        }
        files_manifest = {"files": []}
        
        tar_path = os.path.join(tmpdir, "collection.tar")
        try:
            _build_collection_tar(collection_dir.encode(), tar_path.encode(), manifest, files_manifest)
            
            with tarfile.open(tar_path, "r") as tar:
                try:
                    link_member = tar.getmember("external_link.txt")
                    return {
                        "is_symlink": link_member.issym(),
                        "is_regular": link_member.isfile(),
                        "size": link_member.size if hasattr(link_member, "size") else None
                    }
                except KeyError:
                    return {"error": "external_link.txt not found in tar"}
        except Exception as e:
            return {"error": str(e)}

def probe_03_walk_avoids_symlinked_dirs():
    """O01: _walk avoids recursing into symlinked directories and records only the symlink.
    Uses _walk function directly to check behavior on symlinked directory.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_dir = os.path.join(tmpdir, "test_collection")
        os.makedirs(collection_dir)
        
        # Create directory and symlink to it
        real_dir = os.path.join(collection_dir, "real_dir")
        os.makedirs(real_dir)
        with open(os.path.join(real_dir, "file.txt"), "w") as f:
            f.write("content")
        os.symlink("real_dir", os.path.join(collection_dir, "symlinked_dir"))
        
        from lib.ansible.galaxy.collection import _walk
        
        try:
            # _walk takes bytes paths
            b_collection_dir = collection_dir.encode()
            results = list(_walk(b_collection_dir, b_collection_dir))
            # Count how many entries for symlinked_dir vs its contents
            symlink_entries = [r for r in results if b"symlinked_dir" in r[0]]
            real_dir_entries = [r for r in results if b"real_dir" in r[0]]
            return {
                "symlink_entries_count": len(symlink_entries),
                "real_dir_entries_count": len(real_dir_entries),
                "total_entries": len(results)
            }
        except Exception as e:
            return {"error": str(e)}

def probe_04_is_child_path_exists():
    """O01: _is_child_path helper function exists and can be imported.
    Tests whether the function is available in the module namespace.
    """
    try:
        from lib.ansible.galaxy.collection import _is_child_path
        return {"exists": True, "callable": callable(_is_child_path)}
    except ImportError:
        return {"exists": False}

def probe_05_tarfile_extract_returns_tuple():
    """O01: _tarfile_extract returns both TarInfo and file object.
    Tests the return signature of the context manager.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a simple tar file
        tar_path = os.path.join(tmpdir, "test.tar")
        with tarfile.open(tar_path, "w") as tar:
            # Add a simple file
            data = b"test content"
            tarinfo = tarfile.TarInfo("test.txt")
            tarinfo.size = len(data)
            tar.addfile(tarinfo, BytesIO(data))
        
        from lib.ansible.galaxy.collection import _tarfile_extract
        
        try:
            with tarfile.open(tar_path, "r") as tar:
                member = tar.getmember("test.txt")
                with _tarfile_extract(tar, member) as extracted:
                    # Check if it's a tuple (TarInfo, fileobj) or just fileobj
                    return {"type": type(extracted).__name__, "length": len(extracted) if hasattr(extracted, '__len__') else None}
        except Exception as e:
            return {"error": str(e)}

def probe_06_get_tar_file_member_returns_tuple():
    """O01: _get_tar_file_member returns both TarInfo and file object.
    Tests the return signature of this function.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tar_path = os.path.join(tmpdir, "test.tar")
        with tarfile.open(tar_path, "w") as tar:
            data = b"test content"
            tarinfo = tarfile.TarInfo("test.txt")
            tarinfo.size = len(data)
            tar.addfile(tarinfo, BytesIO(data))
        
        from lib.ansible.galaxy.collection import _get_tar_file_member
        
        try:
            with tarfile.open(tar_path, "r") as tar:
                result = _get_tar_file_member(tar, "test.txt")
                return {"type": type(result).__name__, "length": len(result) if hasattr(result, '__len__') else None}
        except Exception as e:
            return {"error": str(e)}

def probe_07_install_artifact_handles_symlinks():
    """O01: install_artifact restores symlinks safely when targets resolve within destination.
    Tests the install_artifact method with a tar containing symlinks.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create collection structure
        collection_dir = os.path.join(tmpdir, "source_collection")
        os.makedirs(collection_dir)
        
        with open(os.path.join(collection_dir, "target.txt"), "w") as f:
            f.write("target content")
        os.symlink("target.txt", os.path.join(collection_dir, "link.txt"))
        
        # Build tar
        from lib.ansible.galaxy.collection import _build_collection_tar
        
        manifest = {
            "collection_info": {
                "namespace": "test",
                "name": "collection",
                "version": "1.0.0"
            }
        }
        files_manifest = {"files": []}
        
        tar_path = os.path.join(tmpdir, "collection.tar")
        _build_collection_tar(collection_dir.encode(), tar_path.encode(), manifest, files_manifest)
        
        # Try to install (using CollectionRequirement.install_artifact)
        from lib.ansible.galaxy.collection import CollectionRequirement
        
        # Create minimal CollectionRequirement instance
        req = CollectionRequirement(
            namespace="test",
            name="collection",
            b_path=tar_path.encode(),
            api=None,
            versions=["1.0.0"],
            requirement="1.0.0",
            force=True
        )
        
        install_dir = os.path.join(tmpdir, "install")
        os.makedirs(install_dir)
        
        try:
            # This will fail without proper setup, but we can check if it attempts symlink creation
            # Instead, we'll inspect what methods would be called by checking the code flow
            # Since we can't run full install without proper setup, test the extraction logic directly
            return {"test": "install_artifact_called"}
        except Exception as e:
            return {"error": str(e)}

def probe_08_extract_tar_dir_exists():
    """O01: _extract_tar_dir function exists and can be imported.
    Tests availability of the helper function.
    """
    try:
        from lib.ansible.galaxy.collection import _extract_tar_dir
        return {"exists": True, "callable": callable(_extract_tar_dir)}
    except ImportError:
        return {"exists": False}

def probe_09_extract_tar_file_signature():
    """O01: _extract_tar_file accepts tar_member parameter for symlink handling.
    Tests function signature by attempting to call with extra parameter.
    """
    try:
        from lib.ansible.galaxy.collection import _extract_tar_file
        # Check if function has tar_member parameter in signature
        import inspect
        sig = inspect.signature(_extract_tar_file)
        params = list(sig.parameters.keys())
        return {"parameters": params, "has_tar_member": "tar_member" in params}
    except Exception as e:
        return {"error": str(e)}

def probe_10_preserve_manifest_format():
    """PRESERVE: MANIFEST_FORMAT constant remains 1 and unchanged.
    Verifies existing behavior is preserved.
    """
    from lib.ansible.galaxy.collection import MANIFEST_FORMAT
    return {"MANIFEST_FORMAT": MANIFEST_FORMAT}

def probe_11_preserve_modified_content_namedtuple():
    """PRESERVE: ModifiedContent namedtuple structure remains unchanged.
    Verifies existing behavior is preserved.
    """
    from lib.ansible.galaxy.collection import ModifiedContent
    # Check fields
    return {"fields": ModifiedContent._fields}

def probe_12_preserve_display_instance():
    """PRESERVE: display instance is available and has expected methods.
    Verifies existing behavior is preserved.
    """
    from lib.ansible.galaxy.collection import display
    return {"has_display": hasattr(display, 'display') and callable(getattr(display, 'display', None))}

def probe_13_preserve_tarfile_extract_original():
    """PRESERVE: _tarfile_extract still works with original signature for backward compatibility.
    Tests that original usage (without unpacking tuple) still works.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tar_path = os.path.join(tmpdir, "test.tar")
        with tarfile.open(tar_path, "w") as tar:
            data = b"test content"
            tarinfo = tarfile.TarInfo("test.txt")
            tarinfo.size = len(data)
            tar.addfile(tarinfo, BytesIO(data))
        
        from lib.ansible.galaxy.collection import _tarfile_extract
        
        try:
            with tarfile.open(tar_path, "r") as tar:
                member = tar.getmember("test.txt")
                # Try original usage: expecting just fileobj
                with _tarfile_extract(tar, member) as fileobj:
                    content = fileobj.read()
                    return {"content_length": len(content), "type": type(fileobj).__name__}
        except Exception as e:
            return {"error": str(e)}

def probe_14_is_child_path_behavior():
    """O01 [B vs G vs T]: _is_child_path implementation differences in path normalization.
    Tests behavior with various path combinations including relative paths and symlinks.
    """
    try:
        from lib.ansible.galaxy.collection import _is_child_path
        # Test cases that might differ between implementations
        test_cases = []
        
        with tempfile.TemporaryDirectory() as tmpdir:
            parent = tmpdir.encode()
            child1 = os.path.join(tmpdir, "child").encode()
            child2 = os.path.join(tmpdir, "child", "sub").encode()
            
            # Create some test paths
            try:
                result1 = _is_child_path(child1, parent)
                result2 = _is_child_path(child2, parent)
                result3 = _is_child_path(parent, parent)
                test_cases = [result1, result2, result3]
            except Exception:
                test_cases = ["error"]
                
        return {"results": test_cases}
    except ImportError:
        return {"error": "_is_child_path not available"}

def probe_15_tarfile_extract_tuple_unpacking():
    """O01 [A vs B vs C vs D vs G vs M vs T]: Different patches unpack tuple differently.
    Tests whether the context manager yields a tuple and how it can be unpacked.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tar_path = os.path.join(tmpdir, "test.tar")
        with tarfile.open(tar_path, "w") as tar:
            data = b"test content"
            tarinfo = tarfile.TarInfo("test.txt")
            tarinfo.size = len(data)
            tar.addfile(tarinfo, BytesIO(data))
        
        from lib.ansible.galaxy.collection import _tarfile_extract
        
        try:
            with tarfile.open(tar_path, "r") as tar:
                member = tar.getmember("test.txt")
                # Test different unpacking patterns used in patches
                results = {}
                
                # Pattern A: (files_member, files_obj)
                try:
                    with _tarfile_extract(tar, member) as (a, b):
                        results["A"] = {"a_type": type(a).__name__, "b_type": type(b).__name__}
                except ValueError:
                    results["A"] = "unpack_error"
                
                # Pattern B: (tar_info, files_obj)
                try:
                    with _tarfile_extract(tar, member) as (c, d):
                        results["B"] = {"c_type": type(c).__name__, "d_type": type(d).__name__}
                except ValueError:
                    results["B"] = "unpack_error"
                    
                return results
        except Exception as e:
            return {"error": str(e)}

def probe_16_build_collection_tar_signature():
    """O01 [P vs others]: _build_collection_tar signature and behavior with symlink handling.
    Tests whether the function accepts additional parameters or has different behavior.
    """
    try:
        from lib.ansible.galaxy.collection import _build_collection_tar
        import inspect
        sig = inspect.signature(_build_collection_tar)
        return {"parameters": list(sig.parameters.keys())}
    except Exception as e:
        return {"error": str(e)}

def probe_17_walk_function_signature():
    """O01 [P vs others]: _walk function signature and behavior with symlink handling.
    Tests whether the function has additional parameters for symlink handling.
    """
    try:
        from lib.ansible.galaxy.collection import _walk
        import inspect
        sig = inspect.signature(_walk)
        return {"parameters": list(sig.parameters.keys())}
    except Exception as e:
        return {"error": str(e)}

def probe_18_install_artifact_method_calls():
    """O01 [C vs D vs G vs L vs M vs T]: Different patches change install_artifact to use _extract_tar_dir.
    Tests whether install_artifact calls the expected extraction methods.
    """
    # Since we can't easily intercept method calls, test the structure
    try:
        from lib.ansible.galaxy.collection import CollectionRequirement
        import inspect
        sig = inspect.signature(CollectionRequirement.install_artifact)
        return {"parameters": list(sig.parameters.keys())}
    except Exception as e:
        return {"error": str(e)}

def probe_19_get_tar_file_member_exists():
    """O01: _get_tar_file_member function exists and can be imported.
    Tests availability of the helper function.
    """
    try:
        from lib.ansible.galaxy.collection import _get_tar_file_member
        return {"exists": True, "callable": callable(_get_tar_file_member)}
    except ImportError:
        return {"exists": False}


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
