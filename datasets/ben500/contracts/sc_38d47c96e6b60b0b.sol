contract VernamWhiteListDeposit {
    address[] public whitelistedParticipants;
    mapping(address => bool) public isWhitelisted;
    uint256 public registrationDeadline;

    function() public payable {
        require(block.timestamp <= registrationDeadline);
        isWhitelisted[msg.sender] = true;
        whitelistedParticipants.push(msg.sender);
        return;
    }
}