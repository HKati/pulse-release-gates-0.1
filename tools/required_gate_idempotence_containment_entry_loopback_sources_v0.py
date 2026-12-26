"""Pinned data-only witness for the selected Linux x86-64 loopback success path.

Inspect existing bounded archives. No execution, binary-equivalence inference,
build authentication or general libc/network qualification is performed.
"""
from functools import lru_cache

import check_required_gate_idempotence_containment_entry_plan_v0 as plan
import required_gate_idempotence_containment_entry_native_v0 as common
import required_gate_idempotence_containment_entry_loopback_contract_v0 as contract

_G = "glibc-2.41/"
_L = _G + "sysdeps/unix/sysv/linux/"
_B = "bubblewrap-0.12.0/"
_G_NAMES = (_G + "socket/opensock.c", _G + "sysdeps/unix/syscalls.list", *(
    _L + name for name in (
        "bind.c", "close.c", "close_nocancel.c", "if_index.c", "internal-ioctl.h", "ioctl.c",
        "kernel-features.h", "not-cancel.h", "recv.c", "sendto.c", "socket.c", "syscalls.list",
        "x86_64/64/arch-syscall.h", "x86_64/kernel-features.h", "x86_64/syscalls.list")))
# SHA-256 of the canonical ordered list of (member, size_bytes, sha256) records.
_G_MEMBERS = "5bebd2b28fc3694484524d7ff219725aadeaa861f398cada97dab4da04e51761"
_UTILS = {"size_bytes": 7818, "sha256": "a62180bf1cecc785e3cebc7957ea73f7e016395d6fce6bdc55fcec865396152d"}


def _read(row):
    raw = common.read_regular(common.ROOT / row["path"], row["size_bytes"])
    common.need(common.binding(raw) == {k: row[k] for k in ("size_bytes", "sha256")},
                "loopback_carrier")
    return raw


def _patch_scope(bwrap, debian_bwrap, debian_glibc):
    series, patches = plan._sc_quilt(debian_bwrap)
    common.need(series == plan.SELECTION["bubblewrap_source"]["patch_series"] and len(patches) == 1,
                "loopback_bwrap_series")
    sections = patches["debian/patches/" + series[0]]
    common.need(len(sections) == 1 and sections[0]["old_path"] == sections[0]["new_path"] == "bubblewrap.c"
                and len(sections[0]["hunks"]) == 1, "loopback_bwrap_patch")
    plan._sc_check_hunk_context(plan._sc_text(bwrap, _B + "bubblewrap.c"), sections[0])
    hunk = sections[0]["hunks"][0]
    for side in ("removed", "added"):
        tokens = plan._sc_c_tokens("\n".join(hunk[side]))
        common.need(len(tokens) == 5 and tokens[:2] == ["die", "("] and tokens[2].startswith('"')
                    and tokens[3:] == [")", ";"], "loopback_bwrap_diagnostic")
    _, patches = plan._sc_quilt(debian_glibc)
    selected = {name.removeprefix(_G) for name in _G_NAMES + contract.GLIBC_HEADERS}
    common.need(not any(section[key] in selected for patch in patches.values()
                        for section in patch for key in ("old_path", "new_path")), "loopback_glibc_patch")


def _route(bwrap, glibc):
    def tokens(name):
        return plan._sc_c_tokens(plan._sc_text(bwrap if name.startswith(_B) else glibc, name))

    launcher = tokens(_B + "bubblewrap.c")
    plan._sc_once(launcher, 'if(strcmp(arg,"--unshare-net")==0){opt_unshare_net=true;}')
    plan._sc_order(plan._sc_function(launcher, "main"), (
        "if(opt_unshare_net)clone_flags|=CLONE_NEWNET;", "switch_to_user_with_privs();",
        "if(opt_unshare_net)loopback_setup();", "old_umask=umask(0);"))
    net = tokens(_B + "network.c")
    plan._sc_order(plan._sc_function(net, "loopback_setup"), (
        "cleanup_fd int rtnl_fd=-1", "src_addr.nl_pid=getpid()", 'if_nametoindex("lo")',
        "socket(PF_NETLINK,SOCK_RAW|SOCK_CLOEXEC,NETLINK_ROUTE)", "bind(rtnl_fd,",
        "rtnl_setup_request(buffer,RTM_NEWADDR,", "rtnl_do_request(rtnl_fd,header)",
        "rtnl_setup_request(buffer,RTM_NEWLINK,", "rtnl_do_request(rtnl_fd,header)"))
    plan._sc_order(plan._sc_function(net, "rtnl_setup_request"), (
        "static uint32_t counter=0;", "header->nlmsg_seq=counter++;", "header->nlmsg_pid=getpid();"))
    plan._sc_order(plan._sc_function(net, "rtnl_read_reply"), (
        "rheader->nlmsg_seq!=seq_nr", "rheader->nlmsg_pid!=getpid()", "NLMSG_ERROR", "NLMSG_DONE"))
    plan._sc_once(net, "TEMP_FAILURE_RETRY(sendto(rtnl_fd,")
    plan._sc_once(net, "TEMP_FAILURE_RETRY(recv(rtnl_fd,buffer,sizeof(buffer),0))")
    plan._sc_once(tokens(_B + "utils.h"), "if(fd!=-1)(void)close(fd);")
    plan._sc_order(plan._sc_function(tokens(_L + "if_index.c"), "__if_nametoindex"), (
        "fd=__opensock()", "__ioctl(fd,SIOCGIFINDEX,&ifr)", "__close_nocancel_nostatus(fd);return ifr.ifr_ifindex;"))
    plan._sc_order(plan._sc_function(tokens(_G + "socket/opensock.c"), "__opensock"), (
        "type=SOCK_DGRAM|SOCK_CLOEXEC", "fd=__socket(AF_UNIX,type,0);if(fd>=0)return fd;",
        "fd=__socket(AF_INET,type,0)", "fd=__socket(AF_INET6,type,0)"))
    plan._sc_once(tokens(_L + "ioctl.c"), "INTERNAL_SYSCALL_CALL(ioctl,fd,request,arg)")
    plan._sc_once(tokens(_L + "internal-ioctl.h"), "return false;")
    plan._sc_once(tokens(_L + "not-cancel.h"), "__close_nocancel(fd);")
    plan._sc_once(tokens(_L + "close_nocancel.c"), "INLINE_SYSCALL_CALL(close,fd)")
    plan._sc_once(tokens(_L + "close.c"), "SYSCALL_CANCEL(close,fd)")
    pid = ["getpid", "-", "getpid", "Ei:", "__getpid", "getpid"]
    for path in (_G + "sysdeps/unix/syscalls.list", _L + "syscalls.list"):
        common.need(sum(line.split() == pid for line in plan._sc_text(glibc, path).splitlines()) == 1,
                    "loopback_pid_alias")
    common.need(not any(line.split()[:1] == ["getpid"] for line in
                        plan._sc_text(glibc, _L + "x86_64/syscalls.list").splitlines()),
                "loopback_pid_override")
    features = tokens(_L + "kernel-features.h")
    arch = tokens(_L + "x86_64/kernel-features.h")
    plan._sc_once(arch, "#include_next <kernel-features.h>")
    common.need("__ASSUME_RECV_SYSCALL" not in features + arch, "loopback_recv_selection")
    for name in ("SOCKET", "BIND", "SENDTO", "RECVFROM"):
        plan._sc_once(features, "#define __ASSUME_" + name + "_SYSCALL 1")
    plan._sc_once(tokens(_L + "socket.c"), "INLINE_SYSCALL_CALL(socket,fd,type,domain)")
    plan._sc_once(tokens(_L + "bind.c"), "INLINE_SYSCALL_CALL(bind,fd,addr.__sockaddr__,len)")
    plan._sc_once(tokens(_L + "sendto.c"), "SYSCALL_CANCEL(sendto,fd,buf,len,flags,addr.__sockaddr__,addrlen)")
    plan._sc_once(tokens(_L + "recv.c"), "SYSCALL_CANCEL(recvfrom,fd,buf,len,flags,NULL,NULL)")
    numbers = tokens(_L + "x86_64/64/arch-syscall.h")
    for name, nr in (("close", 3), ("ioctl", 16), ("getpid", 39), ("socket", 41), ("sendto", 44),
                     ("recvfrom", 45), ("bind", 49)):
        plan._sc_once(numbers, f"#define __NR_{name} {nr}")


@lru_cache(maxsize=1)
def _inspect(braw, bdeb, graw, gdeb, linux):
    # The cache key contains exact fresh bytes. Store only an immutable successful result.
    def unpack(raw, count, limit, names=None):
        return plan._tar_members(raw, count_limit=count, decoded_limit=limit,
                                 member_limit=2 * 1024**2, selected=names)
    b = unpack(braw, 128, 1024**2)
    g = unpack(graw, 24576, 256 * 1024**2, set(_G_NAMES + contract.GLIBC_HEADERS))
    grows = plan._sc_member_bindings(g, _G_NAMES)
    common.need(common.binding(common.canonical(grows))["sha256"] == _G_MEMBERS, "loopback_glibc_members")
    bselect = {**common.REVIEWED_MEMBERS, _B + "utils.h": _UTILS}
    brows = plan._sc_member_bindings(b, sorted(bselect))
    common.need(all(common.binding(b[n]) == pin for n, pin in bselect.items()), "loopback_bwrap_members")
    _patch_scope(b, unpack(bdeb, 64, 256 * 1024), unpack(gdeb, 512, 4 * 1024**2))
    _route(b, g)
    return (common.canonical({"glibc_members": grows, "bubblewrap_members": brows}),
            common.canonical(contract.derive(b, g, linux)))


def verify_route(arguments_raw):
    """Select the original argument bytes and the first, AF_UNIX lookup success only."""
    exact = b"".join(v.encode("ascii") + b"\0" for v in plan._launch({})["arguments"])
    common.need(type(arguments_raw) is bytes and arguments_raw == exact
                and exact.split(b"\0").count(b"--unshare-net") == 1, "loopback_arguments")
    g = plan.SELECTION["glibc_source"]
    b = plan.SELECTION["bubblewrap_source"]["new_source_files"]
    originals = [b[2], b[0], *g["original_parts"], g["debian_carrier"]]
    raw = [_read(row) for row in originals]
    joined = b"".join(raw[2:-1])
    joined_binding = common.binding(joined)
    common.need(joined_binding == g["joined_original_archive"], "loopback_joined_glibc")
    path = common.capability.HEADER_PACKAGE_PATH
    linux = _read({"path": path, **common.capability.EVIDENCE_BINDINGS[path]})
    try:
        witness_raw, contract_raw = _inspect(raw[0], raw[1], joined, raw[-1], linux)
        witness = common.parse(witness_raw)
    except plan.PlanError as exc:
        raise common.NativeEntryError("loopback_source_contract") from exc
    keys = ("path", "size_bytes", "sha256")
    original = {**witness, "record_type": "required_gate_idempotence_containment_entry_loopback_sources_v0",
                "arguments": common.binding(arguments_raw), "lookup_socket": "AF_UNIX",
                "source_archives": [{k: row[k] for k in keys} for row in originals],
                "joined_glibc": joined_binding, "fallback_supported": False,
                "source_binary_equivalence_verified": False, "native_execution_observed": False,
                "authority_effect": "none"}
    return original, common.parse(contract_raw)


def verify_sources(arguments_raw):
    """Preserve the historical six-archive witness and its canonical digest."""
    return verify_route(arguments_raw)[0]
