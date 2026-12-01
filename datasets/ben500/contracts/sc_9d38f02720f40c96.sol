contract EchoLinkToken {
    address public teamWallet;
    uint64 public creationTimestamp;

    function EchoLinkToken(address _teamWallet) public {
        teamWallet = _teamWallet;
        creationTimestamp = uint64(block.timestamp);
        return;
    }
}