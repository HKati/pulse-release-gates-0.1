"""Static Linux x86-64 loopback projection for the authored B2 success path.

The inputs are exact archived sources and UAPI declarations. Read named
declarations and selected branches only. No preprocessing, compilation,
socket I/O, binary equivalence or inference of host support.
"""
import io
import struct
import tarfile

import check_required_gate_idempotence_containment_entry_plan_v0 as plan
import required_gate_idempotence_containment_entry_native_v0 as common


_LINUX_HEADERS = tuple("include/linux/" + name + ".h" for name in
                       ("if", "if_addr", "in", "netlink", "rtnetlink", "sockios"))
# Canonical mapping from path relative to usr/ to (size_bytes, sha256).
_LINUX_HEADERS_SHA256 = "6831f77cff2c4454e1bad99162ce24c41ded09bf64118ed13430d59749646a5c"


def _linux_headers(package_raw):
    """Read only the selected UAPI members from the existing Debian package."""
    cap = common.capability
    pin = cap.EVIDENCE_BINDINGS[cap.HEADER_PACKAGE_PATH]
    common.need(type(package_raw) is bytes and len(package_raw) == pin["size_bytes"]
                and common.binding(package_raw) == pin, "loopback_linux_package")
    data = cap._xz(cap._ar(package_raw)["data.tar.xz"])
    selected = {"usr/" + name: name for name in _LINUX_HEADERS}
    headers, seen = {}, set()
    # This Debian archive includes unrelated architecture links. Never follow
    # them. Only ordinary selected files may be read, through directory parents.
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for i, member in enumerate(archive):
            name = cap._name(member.name, root=True)
            common.need(i < cap._MAX_TAR_MEMBERS and name not in seen, "loopback_linux_roster")
            seen.add(name)
            if name in (".", "usr", "usr/include", "usr/include/linux"):
                common.need(member.isdir(), "loopback_linux_parent")
            if name not in selected:
                continue
            common.need(member.isreg() and not member.issparse() and 0 < member.size <= 32768,
                        "loopback_linux_member")
            stream = archive.extractfile(member)
            common.need(stream is not None, "loopback_linux_stream")
            with stream:
                raw = stream.read(member.size + 1)
            common.need(len(raw) == member.size, "loopback_linux_read")
            headers[selected[name]] = raw
    common.need(set(headers) == set(_LINUX_HEADERS), "loopback_linux_missing")
    return headers


def _linux_values(headers):
    """Read the selected declarations. No preprocessing or expression evaluation."""
    common.need(type(headers) is dict and set(headers) == set(_LINUX_HEADERS)
                and all(type(b) is bytes and 0 < len(b) <= 32768 for b in headers.values()),
                "loopback_linux_headers")
    bindings = {path: common.binding(raw) for path, raw in headers.items()}
    common.need(common.binding(common.canonical(bindings))["sha256"] == _LINUX_HEADERS_SHA256,
                "loopback_linux_header_identity")
    iface, address, inet, nl, route, sockios = (
        plan._sc_c_tokens(plan._sc_text(headers, name)) for name in _LINUX_HEADERS)

    # Exact member order and types for the selected Linux x86-64 ABI.
    for tokens, fragment in (
        (nl, "struct sockaddr_nl { __kernel_sa_family_t nl_family; unsigned short nl_pad;"
             " __u32 nl_pid; __u32 nl_groups; };"),
        (nl, "struct nlmsghdr { __u32 nlmsg_len; __u16 nlmsg_type; __u16 nlmsg_flags;"
             " __u32 nlmsg_seq; __u32 nlmsg_pid; };"),
        (nl, "struct nlmsgerr { int error; struct nlmsghdr msg; };"),
        (nl, "#define NLMSG_ALIGN(len) (((len)+NLMSG_ALIGNTO-1)&~(NLMSG_ALIGNTO-1))"),
        (nl, "#define NLMSG_HDRLEN ((int)NLMSG_ALIGN(sizeof(struct nlmsghdr)))"),
        (nl, "#define NLMSG_LENGTH(len) ((len)+NLMSG_HDRLEN)"),
        (nl, "#define NLMSG_DATA(nlh) ((void *)(((char *)nlh)+NLMSG_HDRLEN))"),
        (route, "struct rtattr { unsigned short rta_len; unsigned short rta_type; };"),
        (route, "struct ifinfomsg { unsigned char ifi_family; unsigned char __ifi_pad;"
                " unsigned short ifi_type; int ifi_index; unsigned ifi_flags; unsigned ifi_change; };"),
        (route, "#define RTA_ALIGN(len) (((len)+RTA_ALIGNTO-1)&~(RTA_ALIGNTO-1))"),
        (route, "#define RTA_LENGTH(len) (RTA_ALIGN(sizeof(struct rtattr))+(len))"),
        (route, "#define RTA_DATA(rta) ((void*)(((char*)(rta))+RTA_LENGTH(0)))"),
        (address, "struct ifaddrmsg { __u8 ifa_family; __u8 ifa_prefixlen; __u8 ifa_flags;"
                  " __u8 ifa_scope; __u32 ifa_index; };"),
        (inet, "struct in_addr { __be32 s_addr; };"),
        (iface, "struct ifreq { #define IFHWADDRLEN 6 union { char ifrn_name[IFNAMSIZ]; } ifr_ifrn;"
                " union { struct sockaddr ifru_addr; struct sockaddr ifru_dstaddr;"
                " struct sockaddr ifru_broadaddr; struct sockaddr ifru_netmask;"
                " struct sockaddr ifru_hwaddr; short ifru_flags; int ifru_ivalue; int ifru_mtu;"
                " struct ifmap ifru_map; char ifru_slave[IFNAMSIZ]; char ifru_newname[IFNAMSIZ];"
                " void *ifru_data; struct if_settings ifru_settings; } ifr_ifru; };"),
        (iface, "#define ifr_name ifr_ifrn.ifrn_name"),
        (iface, "#define ifr_ifindex ifr_ifru.ifru_ivalue"),
    ):
        plan._sc_once(tokens, fragment)

    values = {}
    for tokens, names in (
        (nl, ("NETLINK_ROUTE", "NLM_F_REQUEST", "NLM_F_ACK", "NLM_F_EXCL", "NLM_F_CREATE",
              "NLM_F_CAPPED", "NLMSG_ERROR", "NLMSG_ALIGNTO")),
        (route, ("RTA_ALIGNTO",)), (address, ("IFA_F_PERMANENT",)), (iface, ("IFNAMSIZ",)),
        (inet, ("INADDR_LOOPBACK",)), (sockios, ("SIOCGIFINDEX",)),
    ):
        for name in names:
            i = plan._sc_once(tokens, ["#", "define", name]) + 3
            common.need(tokens[i + 1] == "#", "loopback_linux_literal")
            values[name] = int(tokens[i].removesuffix("U"), 0)
    for name in ("RTM_NEWADDR", "RTM_NEWLINK", "RT_SCOPE_HOST"):
        i = plan._sc_once(route, [name, "="]) + 2
        common.need(route[i + 1] == ",", "loopback_linux_enum")
        values[name] = int(route[i], 10)
    i = plan._sc_once(address, "enum { IFA_UNSPEC, IFA_ADDRESS, IFA_LOCAL,") + 2
    for ordinal, name in enumerate(address[i:i + 6:2]):
        if ordinal:
            values[name] = ordinal
    i = plan._sc_once(iface, "IFF_UP = 1 << 0,")
    values["IFF_UP"] = int(iface[i + 2]) << int(iface[i + 4])
    return values


_G = "glibc-2.41/"
_L = _G + "sysdeps/unix/sysv/linux/"
GLIBC_HEADERS = (_L + "bits/socket.h", _L + "bits/socket_type.h", _G + "inet/netinet/in.h",
                 _G + "sysdeps/gnu/net/if.h", _L + "bits/ioctls.h")
_GLIBC_HEADERS_SHA256 = "428cb53e3b0f6b38ff0425d7d6e6e9d0c61bdc5b59e4f760494473c0f9339f54"


def _tokens(files, name):
    return plan._sc_c_tokens(plan._sc_text(files, name))


def _literal(tokens, name, following="#"):
    i = plan._sc_once(tokens, ["#", "define", name]) + 3
    common.need(tokens[i + 1] == following, "loopback_define")
    return int(tokens[i], 0)


def _glibc_values(g, values):
    rows = plan._sc_member_bindings(g, GLIBC_HEADERS)
    common.need(common.binding(common.canonical(rows))["sha256"] == _GLIBC_HEADERS_SHA256,
                "loopback_glibc_headers")
    families, types, inet, iface, ioctl = (_tokens(g, path) for path in GLIBC_HEADERS)
    for name in ("UNSPEC", "INET", "NETLINK", "UNIX"):
        plan._sc_once(families, f"#define AF_{name} PF_{name}")
        values["AF_" + name] = _literal(families, "PF_" + ("LOCAL" if name == "UNIX" else name))
    plan._sc_once(families, "#define PF_UNIX PF_LOCAL")
    for field in ("SOCK_DGRAM", "SOCK_RAW", "SOCK_CLOEXEC"):
        i = plan._sc_once(types, [field, "="]) + 2
        common.need(types[i + 1] == ",", "loopback_socket_type")
        values[field] = int(types[i], 8 if types[i].startswith("0") else 10)
    # The source includes glibc's <net/if.h> and <netinet/in.h>. Check
    # their selected values against the Linux declarations separately.
    plan._sc_once(iface, "#define IFNAMSIZ IF_NAMESIZE")
    plan._sc_once(iface, "char ifrn_name[IFNAMSIZ];")
    plan._sc_once(iface, "#define ifr_name ifr_ifrn.ifrn_name")
    plan._sc_once(iface, "#define ifr_ifindex ifr_ifru.ifru_ivalue")
    plan._sc_once(iface, "int ifru_ivalue;")
    i = plan._sc_once(iface, "IFF_UP =") + 2
    j = plan._sc_once(inet, "#define INADDR_LOOPBACK ((in_addr_t)") + 7
    common.need(_literal(iface, "IF_NAMESIZE", "struct") == values["IFNAMSIZ"]
                and _literal(ioctl, "SIOCGIFINDEX") == values["SIOCGIFINDEX"]
                and int(iface[i], 0) == values["IFF_UP"]
                and int(inet[j], 0) == values["INADDR_LOOPBACK"], "loopback_header_disagreement")
    return rows


def _calls(g, occurrences):
    """Expand the selected first-success path using the archived syscall table."""
    for unit, internal, public in (
        ("if_index", "__if_nametoindex", "if_nametoindex"), ("socket", "__socket", "socket"),
        ("ioctl", "__ioctl", "ioctl"), ("bind", "__bind", "bind"),
        ("sendto", "__libc_sendto", "sendto"), ("recv", "__libc_recv", "recv"),
        ("close", "__close", "close"),
    ):
        tokens = _tokens(g, _L + unit + ".c")
        plan._sc_once(tokens, f"weak_alias({internal},{public})")
        body = plan._sc_function(tokens, internal)
        if unit == "if_index":
            plan._sc_order(body, ("#ifndef SIOCGIFINDEX", "#else", "strlen(ifname)>=IFNAMSIZ",
                                  "strncpy(ifr.ifr_name,ifname,sizeof(ifr.ifr_name))",
                                  "fd=__opensock()", "__ioctl(fd,SIOCGIFINDEX,&ifr)",
                                  "__close_nocancel_nostatus(fd);return ifr.ifr_ifindex;"))
        elif unit == "recv":
            plan._sc_once(body, "#elif defined __ASSUME_RECVFROM_SYSCALL "
                          "return SYSCALL_CANCEL(recvfrom,fd,buf,len,flags,NULL,NULL); #else")
        elif unit == "ioctl":
            plan._sc_once(body, "if(!__ioctl_arch(&r,fd,request,arg)){"
                          "r=INTERNAL_SYSCALL_CALL(ioctl,fd,request,arg);")
        elif unit == "close":
            plan._sc_once(body, "return SYSCALL_CANCEL(close,fd);")
        else:
            macro = "SYSCALL_CANCEL" if unit == "sendto" else "INLINE_SYSCALL_CALL"
            plan._sc_once(body, f"#ifdef __ASSUME_{unit.upper()}_SYSCALL return {macro}({unit},")
    table = _tokens(g, _L + "x86_64/64/arch-syscall.h")
    # Only the first successful __opensock path is selected. Translate
    # libc recv to recvfrom using the branch above. Keep adjacent getpid
    # occurrences distinct even though their syscall numbers are equal.
    labels = ("bind_pid", "lookup_socket", "lookup_index", "lookup_close", "route_socket",
              "route_bind", "address_pid", "address_send", "address_reply", "address_reply_pid",
              "link_pid", "link_send", "link_reply", "link_reply_pid", "route_close")
    path = []
    for call in occurrences:
        if call == "if_nametoindex":
            path.extend(("socket", "ioctl", "close"))
        else:
            path.append("recvfrom" if call == "recv" else call)
    common.need(len(path) == len(labels), "loopback_occurrence_count")
    return [{"step": label, "syscall": name, "number": _literal(table, "__NR_" + name)}
            for label, name in zip(labels, path, strict=True)]


def _network(b):
    """Select the successfully acknowledged branch. Preserve both send sites."""
    net = _tokens(b, "bubblewrap-0.12.0/network.c")
    setup = plan._sc_function(net, "loopback_setup")
    plan._sc_order(setup, (
        "cleanup_fd int rtnl_fd=-1;", "char buffer[1024];", "struct sockaddr_nl src_addr={AF_NETLINK,0};",
        "src_addr.nl_pid=getpid();", 'if_loopback=(int)if_nametoindex("lo");', "if(if_loopback<=0)",
        "rtnl_fd=socket(PF_NETLINK,SOCK_RAW|SOCK_CLOEXEC,NETLINK_ROUTE);",
        "r=bind(rtnl_fd,(struct sockaddr *)&src_addr,sizeof(src_addr));",
        "header=rtnl_setup_request(buffer,RTM_NEWADDR,NLM_F_CREATE|NLM_F_EXCL|NLM_F_ACK,"
        "sizeof(struct ifaddrmsg));addmsg=NLMSG_DATA(header);",
        "addmsg->ifa_family=AF_INET;addmsg->ifa_prefixlen=8;addmsg->ifa_flags=IFA_F_PERMANENT;"
        "addmsg->ifa_scope=RT_SCOPE_HOST;addmsg->ifa_index=if_loopback;",
        "ip_addr=add_rta(header,IFA_LOCAL,sizeof(*ip_addr));ip_addr->s_addr=htonl(INADDR_LOOPBACK);",
        "ip_addr=add_rta(header,IFA_ADDRESS,sizeof(*ip_addr));ip_addr->s_addr=htonl(INADDR_LOOPBACK);",
        "if(rtnl_do_request(rtnl_fd,header)!=0)",
        "header=rtnl_setup_request(buffer,RTM_NEWLINK,NLM_F_ACK,sizeof(struct ifinfomsg));"
        "infomsg=NLMSG_DATA(header);infomsg->ifi_family=AF_UNSPEC;infomsg->ifi_type=0;"
        "infomsg->ifi_index=if_loopback;infomsg->ifi_flags=IFF_UP;infomsg->ifi_change=IFF_UP;",
        "if(rtnl_do_request(rtnl_fd,header)!=0)"))
    plan._sc_once(plan._sc_function(net, "rtnl_setup_request"),
                  "size_t len=NLMSG_LENGTH(size);static uint32_t counter=0;memset(buffer,0,len);"
                  "header=(struct nlmsghdr *)buffer;header->nlmsg_len=len;header->nlmsg_type=type;"
                  "header->nlmsg_flags=flags|NLM_F_REQUEST;header->nlmsg_seq=counter++;"
                  "header->nlmsg_pid=getpid();return header;")
    plan._sc_once(plan._sc_function(net, "add_rta"),
                  "size_t rta_size=RTA_LENGTH(size);rta=(struct rtattr *)((char *)header+"
                  "NLMSG_ALIGN(header->nlmsg_len));rta->rta_type=type;rta->rta_len=rta_size;"
                  "header->nlmsg_len=NLMSG_ALIGN(header->nlmsg_len)+rta_size;return RTA_DATA(rta);")
    plan._sc_once(plan._sc_function(net, "rtnl_do_request"),
                  "if(rtnl_send_request(rtnl_fd,header)!=0)return -1;"
                  "if(rtnl_read_reply(rtnl_fd,header->nlmsg_seq)!=0)return -1;return 0;")
    plan._sc_order(plan._sc_function(net, "rtnl_send_request"), (
        "struct sockaddr_nl dst_addr={AF_NETLINK,0};",
        "TEMP_FAILURE_RETRY(sendto(rtnl_fd,(void *)header,header->nlmsg_len,0,"
        "(struct sockaddr *)&dst_addr,sizeof(dst_addr)))"))
    plan._sc_order(plan._sc_function(net, "rtnl_read_reply"), (
        "char buffer[1024];", "TEMP_FAILURE_RETRY(recv(rtnl_fd,buffer,sizeof(buffer),0))",
        "if(rheader->nlmsg_seq!=seq_nr)return -1;if((pid_t)rheader->nlmsg_pid!=getpid())return -1;",
        "if(rheader->nlmsg_type==NLMSG_ERROR){uint32_t *err=NLMSG_DATA(rheader);if(*err==0)return 0;"))
    utils = _tokens(b, "bubblewrap-0.12.0/utils.h")
    plan._sc_once(utils, "#define cleanup_fd __attribute__((cleanup(cleanup_fdp)))")
    plan._sc_once(plan._sc_function(utils, "cleanup_fdp"), "fd=*fdp;if(fd!=-1)(void)close(fd);")

    # Project actual call sites from the pinned functions. Expand each
    # occurrence, including both invocations of the same request helpers.
    # This is deliberately a closed vocabulary for this one source revision.
    helpers = ("rtnl_setup_request", "add_rta", "rtnl_do_request",
               "rtnl_send_request", "rtnl_read_reply")
    ignore = {"if", "while", "sizeof", "NLMSG_LENGTH", "NLMSG_DATA", "NLMSG_NEXT", "NLMSG_ALIGN",
              "RTA_LENGTH", "RTA_DATA", "memset", "htonl", "TEMP_FAILURE_RETRY", "assert", "die_with_error"}
    leaves = {"getpid", "if_nametoindex", "socket", "bind", "sendto", "recv"}

    def expand(tokens, remaining):
        for i, name in enumerate(tokens[:-1]):
            if tokens[i + 1] != "(" or not name.isidentifier() or name in ignore:
                continue
            if name in leaves:
                yield name
            else:
                common.need(name in remaining, "loopback_unselected_call")
                yield from expand(plan._sc_function(net, name), remaining - {name})

    common.need(setup.count("add_rta") == 2, "loopback_request_count")
    calls = [*expand(setup, set(helpers)), "close"]
    common.need(len(calls) == 13 and calls.count("if_nametoindex") == 1, "loopback_helper_route")
    return calls


def _wire(v, index):
    """Build the two requests from the selected declarations, independently of replay."""
    common.uint(index, "loopback_interface_index", 1, 2147483647)
    common.need(v["NLMSG_ALIGNTO"] == v["RTA_ALIGNTO"] == 4, "loopback_alignment")
    # The checked structures and address attributes already end on four-byte boundaries.
    header = struct.Struct("<IHHII")
    attrs = b"".join(struct.pack("<HH", 8, v[key]) + v["INADDR_LOOPBACK"].to_bytes(4, "big")
                     for key in ("IFA_LOCAL", "IFA_ADDRESS"))
    address = struct.pack("<4BI", v["AF_INET"], 8, v["IFA_F_PERMANENT"], v["RT_SCOPE_HOST"], index) + attrs
    link = struct.pack("<BxHiII", v["AF_UNSPEC"], 0, index, v["IFF_UP"], v["IFF_UP"])
    result = []
    flags = v["NLM_F_REQUEST"] | v["NLM_F_ACK"]
    for seq, (kind, extra, body) in enumerate((
        ("RTM_NEWADDR", v["NLM_F_CREATE"] | v["NLM_F_EXCL"], address), ("RTM_NEWLINK", 0, link),
    )):
        prefix = header.pack(header.size + len(body), v[kind], flags | extra, seq, 1)
        # One capped success with the echoed request header is a replay restriction.
        ack = header.pack(2 * header.size + 4, v["NLMSG_ERROR"], v["NLM_F_CAPPED"], seq, 1)
        result.append((prefix + body, ack + bytes(4) + prefix))
    return result


def derive(bwrap, glibc, package):
    """Called only after the existing selection, package and patch-scope checks."""
    occurrences = _network(bwrap)
    headers = _linux_headers(package)
    values = _linux_values(headers)
    rows = _glibc_values(glibc, values)
    return {
        "record_type": "containment_entry_selected_loopback_contract_v0",
        "scope": "linux_x86_64_first_lookup_single_capped_success_per_request",
        "glibc_headers": rows, "linux_package": common.binding(package),
        "linux_headers": {name: common.binding(raw) for name, raw in headers.items()},
        "calls": _calls(glibc, occurrences), "constants": values,
        "index_one": [{"request": req.hex(), "capped_ack": ack.hex()} for req, ack in _wire(values, 1)],
        "buffer_bytes": 1024,
        "reuse_send_buffer": True, "fallback_supported": False, "retry_supported": False,
        "header_consumption_authenticated": False, "source_binary_equivalence_verified": False,
        "native_execution_observed": False, "authority_effect": "none",
    }


def check_interpreter(contract, trace, index):
    """Join the source projection to the actual reader, including the observed index."""
    values = contract["constants"]
    calls = [(row["step"], row["number"]) for row in contract["calls"]]
    common.need(common.canonical(calls) == common.canonical(trace.STEPS), "loopback_syscall_projection")
    lookup = (values["AF_UNIX"], values["SOCK_DGRAM"] | values["SOCK_CLOEXEC"], 0)
    route = (values["AF_NETLINK"], values["SOCK_RAW"] | values["SOCK_CLOEXEC"], values["NETLINK_ROUTE"])
    common.need(trace.BUFFER_BYTES == contract["buffer_bytes"]
                and trace.LOOKUP_SOCKET == lookup and trace.ROUTE_SOCKET == route
                and trace.INDEX_IOCTL == values["SIOCGIFINDEX"]
                and trace._NAME == b"lo".ljust(values["IFNAMSIZ"], b"\0")
                and trace._SOURCE == struct.pack("<HHII", values["AF_NETLINK"], 0, 1, 0)
                and trace._KERNEL == struct.pack("<HHII", values["AF_NETLINK"], 0, 0, 0),
                "loopback_socket_projection")
    for seq, (request, ack) in enumerate(_wire(values, index)):
        common.need(trace._request(seq, index) == request, "loopback_request_projection")
        common.need(trace._ack(request) == ack, "loopback_ack_projection")
