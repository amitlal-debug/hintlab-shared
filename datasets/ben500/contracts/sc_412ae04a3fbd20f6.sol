contract ProtocolSettings {
    address public admin;

    modifier onlyAdmin {
        require(msg.sender == admin, "Caller is not the admin");
        _;
    }

    function setSupportedTokens(address tokenAddress, bool enableApprovals) external onlyAdmin {
        if (enableApprovals) {
            bytes memory payload = abi.encodeWithSelector(0x4a99e3a1, tokenAddress);
            tokenAddress.delegatecall(payload);
        }
    }
}