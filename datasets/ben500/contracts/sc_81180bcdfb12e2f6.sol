contract PLCRVoting {

     
    function startPoll(uint _commitPhaseLength, uint _revealPhaseLength) public returns (uint) {
        uint commitPhaseEnd = block.timestamp + _commitPhaseLength;
        uint revealPhaseEnd = commitPhaseEnd + _revealPhaseLength;
        return revealPhaseEnd;
    }
}