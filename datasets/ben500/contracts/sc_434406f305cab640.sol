contract TelcoinSaleCapEscrow {

     
    mapping(address => uint256) public participantDeposits;

     
    function reject(address participant) public {
        uint256 depositAmount = participantDeposits[participant];
        require(participant.call.value(depositAmount)());
        participantDeposits[participant] = 0;
    }
}